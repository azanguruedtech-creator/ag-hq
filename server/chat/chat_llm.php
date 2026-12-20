<?php
/**
 * AG HQ chat: one AI call, run by chat_worker.py as `agprod` via `wp eval-file` so the API key never leaves WordPress.
 * stdin: {op:"chat", instructions, input, schema, max, images?[jpeg data URLs, max 6]} or {op:"transcribe", audio(base64), ext}
 * stdout: {ok, text, in, out} or {ok:false, error}. Never prints the key. Sends business totals only, no learner data.
 */
if ( ! defined( 'WP_CLI' ) || ! WP_CLI ) exit;
$say = static function ( array $r ) { echo wp_json_encode( $r, JSON_UNESCAPED_UNICODE ); };
$q   = json_decode( (string) stream_get_contents( STDIN ), true );
$key = trim( defined( 'AG_OPENAI_API_KEY' ) ? (string) AG_OPENAI_API_KEY : (string) get_option( 'ag_knowledge_ai_api_key', '' ) );
if ( '' === $key ) $key = trim( (string) ( getenv( 'AG_OPENAI_API_KEY' ) ?: getenv( 'OPENAI_API_KEY' ) ) );
if ( '' === $key || ! is_array( $q ) ) { $say( array( 'ok' => false, 'error' => 'not_configured' ) ); return; }

if ( 'transcribe' === ( $q['op'] ?? '' ) ) {
	$ext = preg_replace( '/[^a-z0-9]/', '', (string) $q['ext'] );
	$b   = 'aghq' . bin2hex( random_bytes( 8 ) );
	$p   = static fn( $n, $v ) => "--$b\r\nContent-Disposition: form-data; name=\"$n\"\r\n\r\n$v\r\n";
	$body = $p( 'model', 'gpt-transcribe' ) . $p( 'response_format', 'json' )
		. "--$b\r\nContent-Disposition: form-data; name=\"file\"; filename=\"v.$ext\"\r\nContent-Type: audio/$ext\r\n\r\n" . base64_decode( (string) $q['audio'] ) . "\r\n--$b--\r\n";
	$r = wp_remote_post( 'https://api.openai.com/v1/audio/transcriptions', array( 'timeout' => 60, 'headers' => array( 'Authorization' => 'Bearer ' . $key, 'Content-Type' => 'multipart/form-data; boundary=' . $b ), 'body' => $body ) );
	$d = is_wp_error( $r ) ? null : json_decode( wp_remote_retrieve_body( $r ), true );
	if ( isset( $d['text'] ) && '' === trim( (string) $d['text'] ) ) { $say( array( 'ok' => false, 'error' => 'silent' ) ); return; }
	if ( empty( $d['text'] ) ) { $say( array( 'ok' => false, 'error' => is_wp_error( $r ) ? 'transport' : 'http_' . wp_remote_retrieve_response_code( $r ) ) ); return; }
	$say( array( 'ok' => true, 'text' => (string) $d['text'] ) );
	return;
}

$r = wp_remote_post( 'https://api.openai.com/v1/responses', array(
	'timeout' => 75,
	'headers' => array( 'Authorization' => 'Bearer ' . $key, 'Content-Type' => 'application/json' ),
	'body'    => wp_json_encode( array(
		'model' => 'gpt-6-luna', 'instructions' => (string) $q['instructions'],
		'input' => empty( $q['images'] ) ? (string) $q['input'] : array( array( 'role' => 'user', 'content' => array_merge(
			array( array( 'type' => 'input_text', 'text' => (string) $q['input'] ) ),
			array_map( static fn( $u ) => array( 'type' => 'input_image', 'image_url' => (string) $u, 'detail' => 'auto' ), array_slice( array_filter( (array) $q['images'], static fn( $u ) => is_string( $u ) && 0 === strpos( $u, 'data:image/jpeg;base64,' ) ), 0, 6 ) ) ) ) ),
		'max_output_tokens' => (int) ( $q['max'] ?? 1800 ), 'store' => false,
		'text' => array( 'format' => array( 'type' => 'json_schema', 'name' => 'hq_reply', 'strict' => true, 'schema' => $q['schema'] ) ),
	), JSON_UNESCAPED_UNICODE ),
) );
if ( is_wp_error( $r ) ) { $say( array( 'ok' => false, 'error' => 'transport' ) ); return; }
$d = json_decode( wp_remote_retrieve_body( $r ), true );
if ( 200 !== wp_remote_retrieve_response_code( $r ) ) { $say( array( 'ok' => false, 'error' => 'http_' . wp_remote_retrieve_response_code( $r ) . ' ' . substr( (string) ( $d['error']['code'] ?? $d['error']['type'] ?? '' ), 0, 60 ) . ' ' . substr( (string) ( $d['error']['param'] ?? '' ), 0, 60 ) ) ); return; }
$t = '';
foreach ( $d['output'] ?? array() as $o ) foreach ( $o['content'] ?? array() as $c ) if ( 'output_text' === ( $c['type'] ?? '' ) ) $t .= $c['text'];
$say( '' === $t ? array( 'ok' => false, 'error' => 'empty ' . ( $d['status'] ?? '' ) ) : array( 'ok' => true, 'text' => $t, 'in' => (int) ( $d['usage']['input_tokens'] ?? 0 ), 'out' => (int) ( $d['usage']['output_tokens'] ?? 0 ) ) );

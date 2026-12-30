<?php
/**
 * AG HQ: who uses Quran+ and Quran Practice, day by day, paid and not paid. Read-only: SELECT queries only, counts only.
 * No name, phone, email or user id leaves this script; any count of 1-9 people is written as null.
 * Run: wp eval-file usage.php [raw]   (needs the theme and plugins: ag_get_user_entitlements). Cron writes data/usage.json.
 * The word-check numbers live on the server only for each learner's latest day, so the run just after midnight is the full one;
 * older days are kept from the last usage.json (path in the environment: AG_HQ_USAGE_OLD).
 */
if ( ! defined( 'ABSPATH' ) || ! function_exists( 'ag_get_user_entitlements' ) ) exit( 1 );
global $wpdb;
$p = $wpdb->prefix; $raw = in_array( 'raw', (array) ( $args ?? array() ), true );
$tz = new DateTimeZone( 'Asia/Kolkata' ); $today = new DateTimeImmutable( 'today', $tz );
$file = (string) getenv( 'AG_HQ_USAGE_OLD' );
$old = '' !== $file && is_readable( $file ) ? json_decode( (string) file_get_contents( $file ), true ) : null;
$keep = array(); foreach ( (array) ( $old['days'] ?? array() ) as $d ) $keep[ $d['day'] ] = $d;
$from = $today->modify( $keep ? '-3 days' : '-7 days' );
$utc  = $from->setTimezone( new DateTimeZone( 'UTC' ) )->format( 'Y-m-d H:i:s' );
$skip = array(); // staff and the team's own test accounts
foreach ( get_users( array( 'role__not_in' => array( 'subscriber', 'customer', 'student' ), 'fields' => 'ID' ) ) as $u ) if ( user_can( (int) $u, 'edit_posts' ) || user_can( (int) $u, 'manage_options' ) ) $skip[ (int) $u ] = 1;
foreach ( array_filter( array_map( 'absint', explode( ',', (string) get_option( 'ag_practice_test_users', '' ) ) ) ) as $u ) $skip[ $u ] = 1;
foreach ( array_filter( array_map( 'absint', explode( ',', (string) getenv( 'AG_HQ_TEST_USERS' ) ) ) ) as $u ) $skip[ $u ] = 1;
$plan = array();
$group = static function ( int $u ) use ( &$plan ) {
	if ( isset( $plan[ $u ] ) ) return $plan[ $u ];
	$e = ag_get_user_entitlements( $u );
	return $plan[ $u ] = ! empty( $e['live']['has_access'] ) ? 'live' : ( ! empty( $e['homework']['has_access'] ) ? 'teacher_reply' : ( ! empty( $e['basic']['has_access'] ) ? 'course' : 'not_paid' ) );
};
$S = array(); // day => measure => group => set of people
$add = static function ( $day, $what, $u, $n = 0 ) use ( &$S, $group, $skip ) {
	$u = (int) $u; if ( ! $u || isset( $skip[ $u ] ) ) return;
	$g = $group( $u ); $S[ $day ][ $what ][ $g ][ $u ] = ( $S[ $day ][ $what ][ $g ][ $u ] ?? 0 ) + $n;
};
$ev = array( 'quran_opened' => 'opened', 'quran_listen_tapped' => 'listen', 'quran_meaning_opened' => 'meaning', 'quran_practice_opened' => 'practice_opened' );
$guest = array();
foreach ( $wpdb->get_results( $wpdb->prepare( "SELECT DATE(ts + INTERVAL 330 MINUTE) d, event e, user_id u, IF(user_id IS NULL OR user_id=0,session_id,'') s FROM {$p}ag_events WHERE ts>=%s AND screen='quran_plus' AND event IN ('" . implode( "','", array_keys( $ev ) ) . "') GROUP BY 1,2,3,4", $utc ) ) as $r ) {
	if ( (int) $r->u ) { $add( $r->d, 'any', $r->u ); $add( $r->d, $ev[ $r->e ], $r->u ); }
	else { $guest[ $r->d ]['any'][ $r->s ] = 1; $guest[ $r->d ][ $ev[ $r->e ] ][ $r->s ] = 1; }
}
foreach ( $wpdb->get_results( $wpdb->prepare( "SELECT DATE(started_at_utc + INTERVAL 330 MINUTE) d, activity_type a, user_id u, SUM(verified_seconds) s FROM {$p}ag_journey_activity_sessions WHERE started_at_utc>=%s AND activity_type IN ('quran_read','quran_listen') GROUP BY 1,2,3 HAVING s>0", $utc ) ) as $r ) {
	$add( $r->d, 'any', $r->u ); $add( $r->d, 'quran_read' === $r->a ? 'read_time' : 'listen_time', $r->u, (int) $r->s );
}
foreach ( $wpdb->get_results( "SELECT user_id u, meta_value v FROM {$wpdb->usermeta} WHERE meta_key='ag_practice_day'" ) as $r ) {
	$m = maybe_unserialize( $r->v ); $d = preg_replace( '/^(\d{4})(\d\d)(\d\d)$/', '$1-$2-$3', (string) ( $m['d'] ?? '' ) );
	if ( $d >= $from->format( 'Y-m-d' ) && ! empty( $m['all'] ) ) { $add( $d, 'practice_tried', $r->u, (int) $m['all'] ); $add( $d, 'any', $r->u ); if ( ! empty( $m['ok'] ) ) $add( $d, 'practice_result', $r->u, (int) $m['ok'] ); }
}
$names = array( 'course', 'teacher_reply', 'live', 'not_paid' );
$n = static function ( $day, $what ) use ( &$S, $names ) {
	$o = array( 'total' => 0, 'paid' => 0 );
	foreach ( $names as $g ) { $c = count( $S[ $day ][ $what ][ $g ] ?? array() ); $o[ $g ] = $c; $o['total'] += $c; if ( 'not_paid' !== $g ) $o['paid'] += $c; }
	return $o;
};
$sum = static function ( $day, $what, $div ) use ( &$S, $names ) { $paid = $not = 0; foreach ( $names as $g ) { $x = array_sum( $S[ $day ][ $what ][ $g ] ?? array() ); if ( 'not_paid' === $g ) $not += $x; else $paid += $x; } return array( 'paid' => (int) round( $paid / $div ), 'not_paid' => (int) round( $not / $div ) ); };
$stats = (array) get_option( 'ag_practice_stats', array() );
$days = $keep;
for ( $d = $from; $d <= $today; $d = $d->modify( '+1 day' ) ) {
	$k = $d->format( 'Y-m-d' ); $all = (array) ( $stats[ $d->format( 'Ymd' ) ] ?? array() );
	$chk = array( 'people' => $n( $k, 'practice_tried' ), 'recordings' => $sum( $k, 'practice_tried', 1 ), 'people_with_a_result' => $n( $k, 'practice_result' ), 'results' => $sum( $k, 'practice_result', 1 ) );
	$before = $keep[ $k ]['quran_practice']['tried'] ?? null;
	if ( $before && ( $before['people']['total'] ?? 0 ) > $chk['people']['total'] ) $chk = $before; // a learner who came back on a later day has left this one
	$days[ $k ] = array(
		'day' => $k, 'complete' => $k < $today->format( 'Y-m-d' ),
		'quran_plus' => array( 'people' => $n( $k, 'any' ), 'guests_not_logged_in_app_visits' => count( $guest[ $k ]['any'] ?? array() ), 'opened' => $n( $k, 'opened' ), 'tapped_listen' => $n( $k, 'listen' ), 'opened_meaning' => $n( $k, 'meaning' ), 'read_people' => $n( $k, 'read_time' ), 'read_minutes' => $sum( $k, 'read_time', 60 ), 'listen_minutes' => $sum( $k, 'listen_time', 60 ) ),
		'quran_practice' => array( 'opened' => $n( $k, 'practice_opened' ), 'guests_opened_app_visits' => count( $guest[ $k ]['practice_opened'] ?? array() ), 'tried' => $chk, 'people_with_a_result_server_count' => (int) ( $all['checked'] ?? 0 ), 'free_limit_used_up' => (int) ( $all['used_up'] ?? 0 ), 'tapped_plan' => (int) ( $all['plan_from_word'] ?? 0 ) + (int) ( $all['plan_from_limit'] ?? 0 ) ),
	);
}
ksort( $days ); $days = array_slice( array_values( $days ), -90 );
$span = array(); // different people in the last 3 complete days
foreach ( array( 'any', 'practice_tried' ) as $w ) { foreach ( $names as $g ) { $set = array(); for ( $i = 1; $i <= 3; $i++ ) $set += $S[ $today->modify( "-$i days" )->format( 'Y-m-d' ) ][ $w ][ $g ] ?? array(); $span[ 'any' === $w ? 'quran_plus' : 'practice_tried' ][ $g ] = count( $set ); } }
$out = array( 'generated_at' => ( new DateTimeImmutable( 'now', $tz ) )->format( DATE_ATOM ),
	'notes' => 'Days are IST. Counts of logged-in people unless a name says guests. paid = course (recorded only) + teacher_reply + live, by the plan they have NOW, not on that day; an active Free Pass without a course is not_paid. Staff and test accounts are left out. people = opened, listened, read or practised in Quran+ that day. guests_* are app visits without login, not people. practice tried = sent at least one recording to the word check; people_with_a_result = at least one recording gave a word result. practice opened and guests are known only from app 6.2.8 on (28 Dec 2026), older apps do not report them, so use tried for how many people practise. people_with_a_result_server_count, free_limit_used_up and tapped_plan come from the server counter and include staff. Before 2026-12-30 practice tried is too low (kept only for a learner\'s latest day). complete=false means today, still running. null = 1 to 9.',
	'different_people_last_3_complete_days' => $span, 'days' => $days );
if ( ! $raw ) { array_walk_recursive( $out, static function ( &$v, $k ) { if ( is_int( $v ) && $v > 0 && $v < 10 && ! in_array( $k, array( 'recordings', 'results' ), true ) ) $v = null; } ); }
echo wp_json_encode( $out, JSON_UNESCAPED_UNICODE );

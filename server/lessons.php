<?php
/**
 * AG HQ: where learners stop, lesson by lesson. Read-only: SELECT queries only, counts only.
 * No name, phone, email or user id leaves this script; any count of 1-9 learners is written as null.
 * Run: wp eval-file lessons.php   (prints JSON; daily cron writes /var/www/ag_hq/htdocs/data/lessons.json)
 */
if ( ! defined( 'ABSPATH' ) ) exit;
global $wpdb;
$t     = $wpdb->prefix . 'ag_journey_activity_sessions';
$hide  = static fn( int $n ) => $n > 0 && $n < 10 ? null : $n;
$now   = time();
$quiet = 7 * DAY_IN_SECONDS;

// One row per learner and lesson since lesson tracking began.
$rows  = $wpdb->get_results( "SELECT user_id u, content_id c, COUNT(*) n, SUM(verified_seconds) s, UNIX_TIMESTAMP(CONVERT_TZ(MIN(started_at_utc),'+00:00',@@session.time_zone)) f, UNIX_TIMESTAMP(CONVERT_TZ(MAX(last_heartbeat_utc),'+00:00',@@session.time_zone)) l FROM $t WHERE activity_type='lesson_watch' GROUP BY 1,2" );
$since = (string) $wpdb->get_var( "SELECT MIN(started_at_utc) FROM $t WHERE activity_type='lesson_watch'" );
$watch = array(); $last = array(); $first = array();
foreach ( $rows as $r ) {
	$raw = base64_decode( preg_replace( '/^lesson[:_-]/', '', $r->c ), true );
	$id  = $raw && preg_match( '/^post:(\d+)$/', $raw, $m ) ? (int) $m[1] : (int) preg_replace( '/\D/', '', $r->c );
	if ( ! $id ) continue;
	$watch[ $id ]['sec'][] = (int) $r->s;
	$watch[ $id ]['n']     = ( $watch[ $id ]['n'] ?? 0 ) + (int) $r->n;
	if ( empty( $last[ $r->u ] ) || $last[ $r->u ][1] < $r->l ) $last[ $r->u ] = array( $id, (int) $r->l );
	if ( empty( $first[ $r->u ] ) || $first[ $r->u ][1] > $r->f ) $first[ $r->u ] = array( $id, (int) $r->f );
}
$stop = array();
foreach ( $last as $x ) if ( $now - $x[1] > $quiet ) $stop[ $x[0] ] = ( $stop[ $x[0] ] ?? 0 ) + 1;
$median = static function ( array $a ) { sort( $a ); return $a ? $a[ intdiv( count( $a ), 2 ) ] : 0; };
$ref    = static function ( $v ) { $v = maybe_unserialize( $v ); if ( is_array( $v ) ) $v = reset( $v ); if ( is_object( $v ) ) $v = $v->ID ?? 0; return (int) $v; };

$courses = array();
foreach ( $wpdb->get_results( "SELECT t.term_id id, t.name FROM {$wpdb->term_taxonomy} tt JOIN {$wpdb->terms} t USING(term_id) WHERE tt.taxonomy='ag_course_categories' AND tt.count>0" ) as $c ) {
	$posts = $wpdb->get_results( $wpdb->prepare( "SELECT p.ID, p.post_title, p.menu_order FROM {$wpdb->posts} p JOIN {$wpdb->term_relationships} r ON r.object_id=p.ID JOIN {$wpdb->term_taxonomy} tt USING(term_taxonomy_id) WHERE tt.term_id=%d AND p.post_type='ag_courses' AND p.post_status='publish' ORDER BY p.menu_order DESC, p.ID", $c->id ), OBJECT_K );
	if ( ! $posts ) continue;
	$next = array(); $firsts = array(); $free = array();
	foreach ( $wpdb->get_results( "SELECT post_id, meta_key, meta_value FROM {$wpdb->postmeta} WHERE meta_key IN ('next_lesson','first_lesson','free_lesson') AND post_id IN (" . implode( ',', array_map( 'intval', array_keys( $posts ) ) ) . ')' ) as $m ) {
		if ( 'next_lesson' === $m->meta_key ) $next[ (int) $m->post_id ] = $ref( $m->meta_value );
		elseif ( 'free_lesson' === $m->meta_key ) $free[ (int) $m->post_id ] = ! in_array( strtolower( trim( (string) $m->meta_value ) ), array( '', '0', 'no', 'false' ), true );
		elseif ( $m->meta_value && '0' !== $m->meta_value ) $firsts[] = (int) $m->post_id;
	}
	// Longest chain of "next lesson" links = the order learners follow. Lessons outside it are listed after it.
	$best = array();
	foreach ( array_diff( array_keys( $posts ), array_filter( $next ) ) ?: $firsts as $start ) {
		$chain = array(); $x = (int) $start;
		while ( $x && isset( $posts[ $x ] ) && ! isset( $chain[ $x ] ) ) { $chain[ $x ] = 1; $x = $next[ $x ] ?? 0; }
		if ( count( $chain ) > count( $best ) ) $best = $chain;
	}
	$done = array(); $far = array(); $learners = 0; $pos = array_flip( array_keys( $best ) );
	foreach ( $wpdb->get_col( $wpdb->prepare( "SELECT meta_value FROM {$wpdb->usermeta} WHERE meta_key=%s", 'ag_rcj_completed_lessons_' . $c->id ) ) as $v ) {
		$ids = array_unique( array_map( 'intval', (array) maybe_unserialize( $v ) ) );
		$in  = array_intersect( $ids, array_keys( $posts ) );
		if ( ! $in ) continue;
		$learners++;
		$max = -1;
		foreach ( $in as $id ) { $done[ $id ] = ( $done[ $id ] ?? 0 ) + 1; if ( isset( $pos[ $id ] ) ) $max = max( $max, $pos[ $id ] ); }
		if ( $max >= 0 ) $far[ $max ] = ( $far[ $max ] ?? 0 ) + 1;
	}
	$out = array(); $n = 0;
	foreach ( array_keys( $best ) as $id ) {
		$w     = $watch[ $id ] ?? array( 'sec' => array(), 'n' => 0 );
		$u     = count( $w['sec'] );
		$out[] = array( 'no' => ++$n, 'lesson' => html_entity_decode( $posts[ $id ]->post_title ), 'free' => $free[ $id ] ?? false, 'watched' => $hide( $u ), 'times' => $u >= 10 ? $w['n'] : null, 'median_minutes' => $u >= 10 ? round( $median( $w['sec'] ) / 60, 1 ) : null,
		                'last_lesson_then_quiet_7d' => $hide( $stop[ $id ] ?? 0 ), 'completed_all_time' => $hide( $done[ $id ] ?? 0 ), 'furthest_completed_all_time' => $hide( $far[ $n - 1 ] ?? 0 ) );
	}
	$courses[] = array( 'course' => html_entity_decode( $c->name ), 'lessons_in_order' => count( $best ), 'lessons_outside_order' => count( $posts ) - count( $best ), 'learners_with_a_completed_lesson' => $learners, 'lessons' => $out );
}
usort( $courses, static fn( $a, $b ) => $b['learners_with_a_completed_lesson'] <=> $a['learners_with_a_completed_lesson'] );
$quiet_n = count( array_filter( $last, static fn( $x ) => $now - $x[1] > $quiet ) );
$active  = array(); foreach ( $rows as $r ) $active[ $r->u ] = ( $active[ $r->u ] ?? 0 ) + 1;
echo wp_json_encode( array(
	'generated_at' => ( new DateTimeImmutable( 'now', new DateTimeZone( 'Asia/Kolkata' ) ) )->format( DATE_ATOM ),
	'watch_data_since_utc' => $since,
	'notes' => 'Counts of learners only. free = open without a plan, so a fall right after the last free lesson is mostly the paywall, not the teaching. null = 1 to 9 learners (hidden). A lesson that is in two courses has the same watch numbers in both. watched/times/median_minutes/last_lesson_then_quiet_7d come from watch tracking since the date above; median_minutes is verified playing time per learner in all his visits together. completed_all_time and furthest_completed_all_time come from the app\'s own completed-lesson lists, all years.',
	'learners_watched_any_lesson' => count( $last ),
	'of_them_quiet_for_7_days' => $quiet_n,
	'learners_by_number_of_different_lessons' => array( '1' => count( array_filter( $active, static fn( $x ) => 1 === $x ) ), '2-3' => count( array_filter( $active, static fn( $x ) => $x >= 2 && $x <= 3 ) ), '4-9' => count( array_filter( $active, static fn( $x ) => $x >= 4 && $x <= 9 ) ), '10+' => count( array_filter( $active, static fn( $x ) => $x >= 10 ) ) ),
	'courses' => $courses,
), JSON_UNESCAPED_UNICODE );

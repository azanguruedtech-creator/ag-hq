<?php
/**
 * AG HQ data collector. Read-only: SELECT queries only, totals only, no personal data.
 * Run: wp eval-file collect.php [--alert]   (prints JSON on stdout; with --alert also emails alerts)
 * Cron runs it as agprod; root writes the output to /var/www/ag_hq/htdocs/data/metrics.json.
 */
if ( ! defined( 'ABSPATH' ) ) exit;
global $wpdb;
$p   = $wpdb->prefix;
$ist = new DateTimeZone( 'Asia/Kolkata' );
$utc = new DateTimeZone( 'UTC' );
$now = new DateTimeImmutable( 'now', $ist );
$day = static function ( int $ago ) use ( $now, $utc ) {
	$s = $now->setTime( 0, 0 )->modify( "-{$ago} day" );
	return array( $s->setTimezone( $utc )->format( 'Y-m-d H:i:s' ), $s->modify( '+1 day' )->setTimezone( $utc )->format( 'Y-m-d H:i:s' ), $s->format( 'Y-m-d' ) );
};
$paid = "status IN ('wc-completed','wc-processing') AND type='shop_order'";
$q = static function ( $sql, ...$a ) use ( $wpdb ) { return $a ? $wpdb->prepare( $sql, ...$a ) : $sql; };

// Daily series, last 35 IST days.
$series = array();
for ( $i = 34; $i >= 0; $i-- ) {
	list( $from, $to, $label ) = $day( $i );
	$o = $wpdb->get_row( $q( "SELECT COUNT(*) n, COALESCE(SUM(total_amount),0) r FROM {$p}wc_orders WHERE $paid AND date_created_gmt>=%s AND date_created_gmt<%s", $from, $to ) );
	$series[] = array(
		'day'      => $label,
		'orders'   => (int) $o->n,
		'revenue'  => (int) round( $o->r ),
		'pending'  => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$p}wc_orders WHERE type='shop_order' AND status='wc-pending' AND date_created_gmt>=%s AND date_created_gmt<%s", $from, $to ) ),
		'failed'   => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$p}wc_orders WHERE type='shop_order' AND status='wc-failed' AND date_created_gmt>=%s AND date_created_gmt<%s", $from, $to ) ),
		'signups'  => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$wpdb->users} WHERE user_registered>=%s AND user_registered<%s", $from, $to ) ),
		'learners' => (int) $wpdb->get_var( $q( "SELECT COUNT(DISTINCT user_id) FROM {$p}ag_journey_activity_sessions WHERE started_at_utc>=%s AND started_at_utc<%s", $from, $to ) ),
	);
}
list( $from7 ) = $day( 6 );
$learning = $wpdb->get_results( $q( "SELECT activity_type type, COUNT(DISTINCT user_id) users, ROUND(SUM(verified_seconds)/3600,1) hours FROM {$p}ag_journey_activity_sessions WHERE started_at_utc>=%s GROUP BY 1 ORDER BY 3 DESC", $from7 ), ARRAY_A );
$shorts   = $wpdb->get_row( $q( "SELECT COUNT(*) views, COUNT(DISTINCT viewer_hash) viewers, ROUND(SUM(watched_seconds)/3600,1) hours FROM {$p}ag_shorts_views WHERE viewed_at>=%s", $from7 ), ARRAY_A );
$fp       = array(
	'active'      => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$p}ag_fp_passes WHERE revoked_at IS NULL AND merged_at IS NULL AND ends_at>%s", gmdate( 'Y-m-d H:i:s' ) ) ),
	'started_7d'  => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$p}ag_fp_passes WHERE started_at>=%s", $from7 ) ),
);
$ai       = $wpdb->get_row( $q( "SELECT COUNT(*) requests, ROUND(COALESCE(SUM(estimated_cost_usd),0),2) cost_usd FROM {$p}ag_ai_usage WHERE created_at>=%s", $from7 ), ARRAY_A );
$auth401  = $wpdb->get_results( $q( "SELECT reason, COUNT(*) n FROM {$p}ag_auth_401_log WHERE created_at>=%s GROUP BY 1 ORDER BY 2 DESC LIMIT 8", gmdate( 'Y-m-d H:i:s', time() - DAY_IN_SECONDS ) ), ARRAY_A );
$retention = $wpdb->get_results( $q( "SELECT flow, COUNT(*) n FROM {$p}ag_retention_sends WHERE status='sent' AND created_at>=%s GROUP BY 1 ORDER BY 2 DESC", $from7 ), ARRAY_A );

// Alerts: simple rules on yesterday vs the 7 days before it.
$y     = $series[ count( $series ) - 2 ];
$prev  = array_slice( $series, -9, 7 );
$avg   = static function ( $k ) use ( $prev ) { return array_sum( array_column( $prev, $k ) ) / max( 1, count( $prev ) ); };
$alerts = array();
if ( $avg( 'revenue' ) > 0 && $y['revenue'] < 0.5 * $avg( 'revenue' ) ) $alerts[] = sprintf( 'Yesterday revenue Rs %s is under half of the 7-day average (Rs %s).', number_format( $y['revenue'] ), number_format( $avg( 'revenue' ) ) );
if ( $y['failed'] >= max( 5, 3 * $avg( 'failed' ) ) ) $alerts[] = sprintf( 'Failed payments yesterday: %d (7-day average %.1f).', $y['failed'], $avg( 'failed' ) );
if ( $avg( 'orders' ) >= 3 && $y['orders'] === 0 ) $alerts[] = 'No paid orders yesterday.';
if ( $avg( 'learners' ) > 0 && $y['learners'] < 0.5 * $avg( 'learners' ) ) $alerts[] = sprintf( 'Active learners yesterday %d, under half of the 7-day average (%.0f). Check the app.', $y['learners'], $avg( 'learners' ) );
$n401 = array_sum( array_column( $auth401, 'n' ) );
if ( $n401 > 500 ) $alerts[] = "Login errors (401) in the last 24 h: $n401. Check docs/AUTH_401_429_RUNBOOK.md.";

$out = array(
	'generated_at' => $now->format( DATE_ATOM ),
	'series'       => $series,
	'learning_7d'  => $learning,
	'shorts_7d'    => $shorts,
	'free_pass'    => $fp,
	'ai_7d'        => $ai,
	'auth401_24h'  => $auth401,
	'retention_7d' => $retention,
	'alerts'       => $alerts,
);
echo wp_json_encode( $out );

if ( in_array( '--alert', (array) ( $args ?? array() ), true ) && $alerts ) {
	$to = get_option( 'ag_hq_alert_email', get_option( 'admin_email' ) );
	wp_mail( $to, 'AzanGuru HQ alert ' . $now->format( 'd M' ), "Alerts:\n- " . implode( "\n- ", $alerts ) . "\n\nhttps://hq.azanguru.com" );
}

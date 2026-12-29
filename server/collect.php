<?php
/**
 * AG HQ data collector. Read-only: SELECT queries only, totals only, no personal data.
 * Run: wp eval-file collect.php [alert|live]   (prints JSON on stdout; with --alert also emails alerts)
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

// New sales and recurring money apart: mu-plugin ag-sale-type.php (switch ag_sale_split). Without it only the old totals are sent.
$split = function_exists( 'ag_sale_split_on' ) && ag_sale_split_on() ? ag_sales_by_day( $now->modify( '-94 day' )->format( 'Y-m-d' ), $now->format( 'Y-m-d' ) ) : null;
$parts = static function ( string $day ) use ( $split ) {
	return null === $split ? array() : array_map( static function ( $v ) { return (int) round( $v ); }, $split[ $day ] ?? array( 'new_orders' => 0, 'new_revenue' => 0, 'rec_orders' => 0, 'rec_revenue' => 0 ) );
};

// --live: small, fast snapshot for the page (every minute): today + yesterday, last paid order time/amount.
if ( array_intersect( array( 'live', '--live' ), (array) ( $args ?? array() ) ) ) {
	$rows = array();
	foreach ( array( 0, 1 ) as $i ) {
		list( $from, $to, $label ) = $day( $i );
		$o = $wpdb->get_row( $q( "SELECT COUNT(*) n, COALESCE(SUM(total_amount),0) r FROM {$p}wc_orders WHERE $paid AND date_created_gmt>=%s AND date_created_gmt<%s", $from, $to ) );
		$rows[] = array(
			'day'     => $label,
			'orders'  => (int) $o->n,
			'revenue' => (int) round( $o->r ),
			'pending' => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$p}wc_orders WHERE type='shop_order' AND status='wc-pending' AND date_created_gmt>=%s AND date_created_gmt<%s", $from, $to ) ),
			'failed'  => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$p}wc_orders WHERE type='shop_order' AND status='wc-failed' AND date_created_gmt>=%s AND date_created_gmt<%s", $from, $to ) ),
			'signups' => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$wpdb->users} WHERE user_registered>=%s AND user_registered<%s", $from, $to ) ),
		) + $parts( $label );
	}
	$last = $wpdb->get_row( "SELECT date_created_gmt t, total_amount r FROM {$p}wc_orders WHERE $paid ORDER BY date_created_gmt DESC LIMIT 1" );
	echo wp_json_encode( array(
		'generated_at' => $now->format( DATE_ATOM ),
		'today'        => $rows[0],
		'yesterday'    => $rows[1],
		'last_paid'    => $last ? array( 'at' => ( new DateTimeImmutable( $last->t, $utc ) )->setTimezone( $ist )->format( DATE_ATOM ), 'amount' => (int) round( $last->r ) ) : null,
	) );
	return;
}

// Daily series, last 95 IST days.
$series = array();
for ( $i = 94; $i >= 0; $i-- ) {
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
	) + $parts( $label );
}

// Small period filters for the "more numbers" tiles: today, yesterday, last 7 and 30 days (IST). Unique counts are per period.
$periods = array();
foreach ( array( 'today' => array( 0, 0 ), 'yesterday' => array( 1, 1 ), '7d' => array( 6, 0 ), '30d' => array( 29, 0 ) ) as $k => $r ) {
	list( $pf ) = $day( $r[0] );
	list( , $pt ) = $day( $r[1] );
	$a = $wpdb->get_row( $q( "SELECT COUNT(*) requests, COUNT(DISTINCT user_id) users, ROUND(COALESCE(SUM(estimated_cost_usd),0),2) cost_usd FROM {$p}ag_ai_usage WHERE created_at>=%s AND created_at<%s AND answer_source NOT IN ('support_ai','community_ai')", $pf, $pt ), ARRAY_A );
	$cc = $wpdb->get_row( $q( "SELECT COUNT(*) replies, COUNT(DISTINCT user_id) users FROM {$p}ag_ai_usage WHERE answer_source='community_ai' AND created_at>=%s AND created_at<%s", $pf, $pt ), ARRAY_A );
	$sp = $wpdb->get_row( $q( "SELECT COUNT(*) replies, COUNT(DISTINCT user_id) users FROM {$p}ag_ai_usage WHERE answer_source='support_ai' AND created_at>=%s AND created_at<%s", $pf, $pt ), ARRAY_A );
	$sh = $wpdb->get_row( $q( "SELECT COUNT(*) views, COUNT(DISTINCT viewer_hash) viewers FROM {$p}ag_shorts_views WHERE viewed_at>=%s AND viewed_at<%s", $pf, $pt ), ARRAY_A );
	$periods[ $k ] = array(
		'ai'         => array_map( 'floatval', (array) $a ),
		'community_ai' => array_map( 'intval', (array) $cc ),
		'support_ai'   => array_map( 'intval', (array) $sp ),
		'shorts'     => array_map( 'intval', (array) $sh ),
		'fp_started' => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$p}ag_fp_passes WHERE started_at>=%s AND started_at<%s", $pf, $pt ) ),
	);
}
list( $from7 ) = $day( 6 );
$learning = $wpdb->get_results( $q( "SELECT activity_type type, COUNT(DISTINCT user_id) users, ROUND(SUM(verified_seconds)/3600,1) hours FROM {$p}ag_journey_activity_sessions WHERE started_at_utc>=%s GROUP BY 1 ORDER BY 3 DESC", $from7 ), ARRAY_A );
$shorts   = $wpdb->get_row( $q( "SELECT COUNT(*) views, COUNT(DISTINCT viewer_hash) viewers, ROUND(SUM(watched_seconds)/3600,1) hours FROM {$p}ag_shorts_views WHERE viewed_at>=%s", $from7 ), ARRAY_A );
$fp       = array(
	'active'      => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$p}ag_fp_passes WHERE revoked_at IS NULL AND merged_at IS NULL AND ends_at>%s", gmdate( 'Y-m-d H:i:s' ) ) ),
	'started_7d'  => (int) $wpdb->get_var( $q( "SELECT COUNT(*) FROM {$p}ag_fp_passes WHERE started_at>=%s", $from7 ) ),
);
$ai       = $wpdb->get_row( $q( "SELECT COUNT(*) requests, COUNT(DISTINCT user_id) users, ROUND(COALESCE(SUM(estimated_cost_usd),0),2) cost_usd FROM {$p}ag_ai_usage WHERE created_at>=%s AND answer_source NOT IN ('support_ai','community_ai')", $from7 ), ARRAY_A );
$auth401  = $wpdb->get_results( $q( "SELECT reason, COUNT(*) n FROM {$p}ag_auth_401_log WHERE created_at>=%s GROUP BY 1 ORDER BY 2 DESC LIMIT 8", gmdate( 'Y-m-d H:i:s', time() - DAY_IN_SECONDS ) ), ARRAY_A );
$retention = $wpdb->get_results( $q( "SELECT flow, COUNT(*) n FROM {$p}ag_retention_sends WHERE status='sent' AND created_at>=%s GROUP BY 1 ORDER BY 2 DESC", $from7 ), ARRAY_A );

// Alerts: simple rules on yesterday vs the 7 days before it.
$y     = $series[ count( $series ) - 2 ];
$prev  = array_slice( $series, -9, 7 );
$avg   = static function ( $k ) use ( $prev ) { return array_sum( array_column( $prev, $k ) ) / max( 1, count( $prev ) ); };
$alerts = array();
$rk     = null === $split ? 'revenue' : 'new_revenue'; // monthly fees must not hide a weak day of sales
$ok     = null === $split ? 'orders' : 'new_orders';
if ( $avg( $rk ) > 0 && $y[ $rk ] < 0.5 * $avg( $rk ) ) $alerts[] = sprintf( 'Yesterday %s Rs %s is under half of the 7-day average (Rs %s).', null === $split ? 'revenue' : 'new sales', number_format( $y[ $rk ] ), number_format( $avg( $rk ) ) );
if ( $y['failed'] >= max( 5, 3 * $avg( 'failed' ) ) ) $alerts[] = sprintf( 'Failed payments yesterday: %d (7-day average %.1f).', $y['failed'], $avg( 'failed' ) );
if ( $avg( $ok ) >= 3 && $y[ $ok ] === 0 ) $alerts[] = null === $split ? 'No paid orders yesterday.' : 'No new sale yesterday.';
if ( $avg( 'learners' ) > 0 && $y['learners'] < 0.5 * $avg( 'learners' ) ) $alerts[] = sprintf( 'Active learners yesterday %d, under half of the 7-day average (%.0f). Check the app.', $y['learners'], $avg( 'learners' ) );
$n401 = array_sum( array_column( $auth401, 'n' ) );
if ( $n401 > 500 ) $alerts[] = "Login errors (401) in the last 24 h: $n401. Check docs/AUTH_401_429_RUNBOOK.md.";

// Paid orders and revenue by source (Google Ads, YouTube Ads, Facebook...), last 95 days.
// The one classifier lives in the theme; this runs with --skip-themes, so load that file here.
$sources = null;
$src_file = WP_CONTENT_DIR . '/themes/AzanGuru/admin-app-analytics.php';
try {
	if ( ! function_exists( 'ag_order_sources_by_day' ) && is_readable( $src_file ) ) require_once $src_file;
	if ( function_exists( 'ag_order_sources_by_day' ) ) {
		$sources = array( 'labels' => ag_order_reporting_source_labels(), 'days' => array() );
		foreach ( ag_order_sources_by_day( $series[0]['day'], $now->format( 'Y-m-d' ) ) as $r ) {
			$r['revenue'] = (int) round( $r['revenue'] );
			if ( isset( $r['rec_revenue'] ) ) $r['rec_revenue'] = (int) round( $r['rec_revenue'] );
			$sources['days'][] = $r;
		}
	}
} catch ( Throwable $e ) { $sources = null; }

$out = array(
	'generated_at' => $now->format( DATE_ATOM ),
	'sources'      => $sources,
	'series'       => $series,
	'learning_7d'  => $learning,
	'shorts_7d'    => $shorts,
	'free_pass'    => $fp,
	'ai_7d'        => $ai,
	'auth401_24h'  => $auth401,
	'retention_7d' => $retention,
	'periods'      => $periods,
	'alerts'       => $alerts,
);
echo wp_json_encode( $out );

if ( array_intersect( array( 'alert', '--alert' ), (array) ( $args ?? array() ) ) && $alerts ) {
	$to = get_option( 'ag_hq_alert_email', get_option( 'admin_email' ) );
	wp_mail( $to, 'AzanGuru HQ alert ' . $now->format( 'd M' ), "Alerts:\n- " . implode( "\n- ", $alerts ) . "\n\nhttps://hq.azanguru.com" );
}

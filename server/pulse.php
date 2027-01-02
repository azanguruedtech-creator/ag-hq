<?php
/** AG HQ pulse: today so far against earlier days at the same time of day. Counts only, read-only. Called by pulse.py. */
if ( ! defined( 'ABSPATH' ) ) exit;
global $wpdb;
$p   = $wpdb->prefix;
$ist = new DateTimeZone( 'Asia/Kolkata' );
$now = new DateTimeImmutable( 'now', $ist );
$out = array( 'sales' => array() );
$hm  = $now->format( 'H:i:s' );
for ( $i = 0; $i <= 7; $i++ ) {
	$s = $now->setTime( 0, 0 )->modify( "-$i day" );
	$r = array( 'day' => $s->format( 'Y-m-d' ), 'new' => 0, 'new_rs' => 0, 'rec' => 0, 'rec_rs' => 0, 'web' => 0, 'app' => 0, 'day_new' => 0, 'day_new_rs' => 0 );
	$ids = $wpdb->get_col( $wpdb->prepare( "SELECT id FROM {$p}wc_orders WHERE type='shop_order' AND status IN ('wc-completed','wc-processing') AND date_created_gmt>=%s AND date_created_gmt<%s", gmdate( 'Y-m-d H:i:s', $s->getTimestamp() ), gmdate( 'Y-m-d H:i:s', $s->modify( '+1 day' )->getTimestamp() ) ) );
	foreach ( $ids as $id ) {
		$o = wc_get_order( $id );
		if ( ! $o ) continue;
		$t     = (float) $o->get_total();
		$early = ( new DateTimeImmutable( '@' . $o->get_date_created()->getTimestamp() ) )->setTimezone( $ist )->format( 'H:i:s' ) <= $hm;
		if ( 'new' !== ag_sale_type_of( $o ) ) {
			if ( $early ) { $r['rec']++; $r['rec_rs'] += $t; }
			continue;
		}
		$r['day_new']++; $r['day_new_rs'] += $t;
		if ( $early ) { $r['new']++; $r['new_rs'] += $t; $r[ false !== strpos( (string) $o->get_created_via(), 'app' ) ? 'app' : 'web' ]++; }
	}
	$out['sales'][] = $r;
}
$from = max( $now->setTime( 0, 0 )->getTimestamp(), time() - 5 * HOUR_IN_SECONDS ); // HOURS in pulse.py
$otp  = static function ( int $a, int $b ) use ( $wpdb, $p ) {
	$x = $wpdb->get_row( $wpdb->prepare( "SELECT COUNT(*) asked, COALESCE(SUM(s),0) sent, COALESCE(SUM(v),0) login FROM (SELECT phone_hash, MAX(event='sent') s, MAX(event='verified') v FROM {$p}ag_otp_audit WHERE ts>=%d AND ts<%d AND phone_hash<>'' AND event IN ('sent','send_failed','fallback','verified') GROUP BY phone_hash) t", $a, $b ), ARRAY_A );
	return array_map( 'intval', (array) $x );
};
$out['otp']           = $otp( $from, time() );
$out['otp_yesterday'] = $otp( $from - DAY_IN_SECONDS, time() - DAY_IN_SECONDS );
$out['otp_channels']  = $wpdb->get_results( $wpdb->prepare( "SELECT channel, COUNT(*) n, SUM(status='failed') failed FROM {$p}ag_otp_deliveries WHERE queued_at>=%d GROUP BY channel", $from ), ARRAY_A );
$state                = (array) get_option( 'ag_otp_alert_state', array() );
$out['sms_left']      = isset( $state['left'] ) ? (int) $state['left'] : null;
echo wp_json_encode( $out );

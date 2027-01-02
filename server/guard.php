<?php
// Read-only for guard.py. Args: pay hours | quick. Prints JSON: order numbers and counts only, no names, numbers or keys.
global $wpdb; $p = $wpdb->prefix; $out = array();
$paid = "status IN ('wc-completed','wc-processing')";
$out['hours_since_sale'] = (float) $wpdb->get_var( "SELECT TIMESTAMPDIFF(MINUTE, MAX(date_created_gmt), UTC_TIMESTAMP())/60 FROM {$p}wc_orders WHERE type='shop_order' AND $paid AND total_amount>0" );
$out['stuck_processing'] = array_map( 'intval', $wpdb->get_col( "SELECT id FROM {$p}wc_orders WHERE type='shop_order' AND status IN ('wc-pending','wc-failed') AND transaction_id<>'' AND date_created_gmt BETWEEN UTC_TIMESTAMP()-INTERVAL 6 HOUR AND UTC_TIMESTAMP()-INTERVAL 10 MINUTE" ) );
$out['jobs_done_30m'] = (int) $wpdb->get_var( "SELECT COUNT(*) FROM {$p}actionscheduler_actions WHERE status='complete' AND last_attempt_gmt > UTC_TIMESTAMP()-INTERVAL 30 MINUTE" );
$b = get_option( 'updraft_last_backup' );
$out['backup_hours'] = empty( $b['backup_time'] ) ? null : round( ( time() - $b['backup_time'] ) / 3600, 1 );
$out['backup_ok'] = ! empty( $b['success'] );
if ( 'pay' === ( $args[0] ?? '' ) ) {
	$hours = max( 1, (int) ( $args[1] ?? 3 ) ); $lost = array(); $seen = 0; $now = time();
	$s = get_option( 'woocommerce_razorpay_settings' ); $skip = 0; $out['razorpay_ok'] = true;
	do {
		$r = wp_remote_get( 'https://api.razorpay.com/v1/payments?from=' . ( $now - $hours * 3600 ) . '&to=' . ( $now - 600 ) . "&count=100&skip=$skip", array( 'timeout' => 25, 'headers' => array( 'Authorization' => 'Basic ' . base64_encode( $s['key_id'] . ':' . $s['key_secret'] ) ) ) );
		$j = is_wp_error( $r ) ? null : json_decode( wp_remote_retrieve_body( $r ), true );
		if ( ! isset( $j['items'] ) ) { $out['razorpay_ok'] = false; break; }
		foreach ( $j['items'] as $x ) {
			if ( 'captured' !== $x['status'] || ! empty( $x['amount_refunded'] ) ) { continue; }
			$seen++;
			$st = $wpdb->get_var( $wpdb->prepare( "SELECT status FROM {$p}wc_orders WHERE transaction_id=%s LIMIT 1", $x['id'] ) );
			if ( ! in_array( $st, array( 'wc-completed', 'wc-processing', 'wc-refunded' ), true ) ) {
				$lost[] = 'Razorpay ' . wp_date( 'j M H:i', $x['created_at'] ) . ' Rs ' . ( $x['amount'] / 100 ) . ( $st ? " ($st)" : '' );
			}
		}
		$skip += 100;
	} while ( 100 === count( $j['items'] ) && $skip < 1000 );
	if ( function_exists( 'ag_pay_status_cashfree' ) ) {
		foreach ( $wpdb->get_col( $wpdb->prepare( "SELECT id FROM {$p}wc_orders WHERE type='shop_order' AND status IN ('wc-pending','wc-failed','wc-cancelled') AND payment_method='cashfree' AND date_created_gmt BETWEEN UTC_TIMESTAMP()-INTERVAL %d HOUR AND UTC_TIMESTAMP()-INTERVAL 10 MINUTE ORDER BY id DESC LIMIT 20", $hours ) ) as $id ) {
			$o = wc_get_order( $id ); $r = $o ? ag_pay_status_cashfree( $o ) : array();
			if ( 'paid' === ( $r['state'] ?? '' ) ) { $lost[] = "Cashfree order $id Rs " . $o->get_total(); }
		}
	}
	$out['paid_seen'] = $seen; $out['paid_lost'] = $lost;
}
echo wp_json_encode( $out );

const cancellationCategoryLabels = {
  cancel_only: 'Cancel only',
  credit_restore: 'Restore credit',
  credit_restored: 'Credit restored',
  follow_up_required: 'Follow-up required',
  payment_processing: 'Payment processing, refunded if it succeeds',
  pending_hold_release: 'Release pending hold',
  pending_hold_released: 'Pending hold released',
  stripe_refund: 'Refund cash',
  stripe_refund_and_credit_restore: 'Refund cash + restore credit',
  stripe_refund_in_progress: 'Refund in progress',
  stripe_refund_in_progress_and_credit_restored: 'Refund in progress + credit restored',
  stripe_refunded: 'Cash refunded',
  stripe_refunded_and_credit_restored: 'Cash refunded + credit restored',
}

const cancellationFollowUpLabels = {
  existing_or_disputed_refund_state: 'Existing refund state',
  missing_stripe_charge_id: 'Missing Stripe charge',
  payment_state_follow_up: 'Payment state follow-up',
  stripe_refund_failed: 'Stripe refund failed',
}

export function getCancellationCategoryLabel(category) {
  return cancellationCategoryLabels[category] || category || 'Review'
}

export function getCancellationFollowUpLabel(reason) {
  return cancellationFollowUpLabels[reason] || reason || ''
}

// A refund Stripe has not confirmed yet shows as in progress, as in the
// cancellation and change request results.
const removalRefundLabels = {
  approved: 'Refund in progress',
  cancelled: 'Refund cancelled',
  failed: 'Refund failed',
  pending: 'Refund in progress',
  processing: 'Refund in progress',
  succeeded: 'Refunded',
}

export function getRemovalRefundLabel(refundStatus) {
  return removalRefundLabels[refundStatus] || 'Refund'
}

export function getRemovalRefundCountLabel() {
  return 'Refunds queued'
}

export function CancellationFollowUpLabel({ reason }) {
  return createElement('span', null, getCancellationFollowUpLabel(reason))
}

export function RemovalRefundLabel({ refundStatus }) {
  return createElement('strong', null, getRemovalRefundLabel(refundStatus))
}
import { createElement } from 'react'

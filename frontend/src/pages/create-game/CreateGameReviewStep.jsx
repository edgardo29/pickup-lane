import {
  AddressIcon,
  GameDateIcon,
  GameNotesIcon,
  GameTraitIcon,
  PriceIcon,
} from '../../components/GameFactIcons.jsx'
import { FormErrorMessage } from '../../components/FormErrorMessage.jsx'
import {
  StepHeading,
} from './CreateGameControls.jsx'
import {
  buildAddress,
  capitalize,
  formatGamePlayerGroup,
  formatHostPaymentMethods,
  formatMoney,
  formatSkillLevel,
} from './createGameFormatters.js'

export function ReviewStep({
  form,
  isEditMode,
  onCheckCardsAgain,
  onRetryPublishFee,
  paymentMethod,
  publishError,
  publishFee,
  review,
  savedCardsCheck,
}) {
  return (
    <>
      <StepHeading
        title={isEditMode ? 'Review your changes' : 'Review your game'}
        text={
          isEditMode
            ? 'Confirm your updates before saving this community game.'
            : 'Confirm your details before publishing your community game.'
        }
      />

      <section className="create-game-review-card" aria-label="Game review">
        <ReviewSection icon={<GameTraitIcon />} title="Game Setup" variant="setup">
          <div className="create-game-review-setup">
            <ReviewFact label="Player group" value={formatGamePlayerGroup(form.gamePlayerGroup)} />
            <ReviewFact label="Format" value={form.format} />
            <ReviewFact label="Skill level" value={formatSkillLevel(form.skillLevel)} />
            <ReviewFact label="Environment" value={capitalize(form.environment)} />
            <ReviewFact label="Total spots" value={`${form.totalSpots} players`} />
          </div>
        </ReviewSection>

        <ReviewSection icon={<GameDateIcon />} title="When" variant="when">
          <ReviewItem label="Date" value={review.date} />
          <ReviewItem label="Time" value={review.time} />
        </ReviewSection>

        <ReviewSection icon={<AddressIcon />} title="Where" variant="where">
          <ReviewItem label="Venue" value={form.venueName || 'Not added'} />
          <ReviewItem label="Address" value={buildAddress(form) || 'Not added'} />
          <ReviewItem label="Neighborhood" value={form.neighborhood || 'Not added'} />
          <ReviewItem label="Parking note" value={form.parkingNote || 'No parking note added.'} valueVariant="body" />
        </ReviewSection>

        <ReviewSection icon={<PriceIcon />} title="Payment" variant="payment">
          <ReviewItem label="Player price" value={formatMoney(Number(form.price) * 100)} valueVariant="price" />
          <ReviewItem label="Host payment" value={formatHostPaymentReview(form)} valueVariant="body" />
        </ReviewSection>

        <ReviewSection icon={<GameNotesIcon />} title="Notes" variant="notes">
          <ReviewItem label="Game notes" value={form.gameNotes || 'No game notes added.'} valueVariant="body" />
          <ReviewItem label="Host rules" value={form.hostRules || 'No host rules added.'} valueVariant="body" />
        </ReviewSection>
      </section>

      {!isEditMode && <PublishFeeCard fee={publishFee} onRetry={onRetryPublishFee} />}
      {!isEditMode && publishFee.status === 'ready' && publishFee.amountCents > 0 && (
        <PublishCardNotice
          check={savedCardsCheck}
          onCheckAgain={onCheckCardsAgain}
          paymentMethod={paymentMethod}
        />
      )}

      <FormErrorMessage>{publishError}</FormErrorMessage>
    </>
  )
}

// The fee comes from the server's check; review never assumes a free publish.
function PublishFeeCard({ fee, onRetry }) {
  if (fee.status === 'error') {
    return (
      <section className="create-game-fee-card" aria-label="Publish fee">
        <FormErrorMessage>{fee.error}</FormErrorMessage>
        <button className="create-game-secondary" type="button" onClick={onRetry}>
          Retry
        </button>
      </section>
    )
  }

  if (fee.status !== 'ready') {
    return (
      <section className="create-game-fee-card" aria-label="Publish fee">
        <div className="create-game-fee-card__copy" role="status">
          <span>Publish fee</span>
          <small>Checking your publish fee...</small>
        </div>
      </section>
    )
  }

  return (
    <section className="create-game-fee-card" aria-label="Publish fee">
      <div className="create-game-fee-card__copy">
        <span>Publish fee</span>
        {fee.waiverReason === 'first_game_free' && (
          <small>First community game fee waived</small>
        )}
        {fee.waiverReason === 'admin_comp' && <small>Publish fee waived</small>}
      </div>
      <strong>{fee.amountCents === 0 ? 'Free' : formatMoney(fee.amountCents)}</strong>
    </section>
  )
}

// A fee-bearing publication charges the host's preferred saved card.
function PublishCardNotice({ check, onCheckAgain, paymentMethod }) {
  if (paymentMethod) {
    return (
      <p className="create-game-fee-note">
        Charged to {capitalize(paymentMethod.card_brand || 'card')} ending {paymentMethod.card_last4}
      </p>
    )
  }

  return (
    <div className="create-game-fee-note create-game-fee-note--missing">
      <p>Add a card in Payment Methods to pay the publish fee.</p>
      <div className="create-game-fee-note__actions">
        {/* A new tab keeps the details entered here. */}
        <a
          className="create-game-fee-note__link"
          href="/profile/payment-methods"
          rel="noopener noreferrer"
          target="_blank"
        >
          Open Payment Methods
        </a>
        <button
          className="create-game-secondary"
          disabled={check === 'checking'}
          type="button"
          onClick={onCheckAgain}
        >
          {check === 'checking' ? 'Checking...' : 'Check again'}
        </button>
      </div>
      {check === 'error' && <FormErrorMessage>Your saved cards could not be checked.</FormErrorMessage>}
    </div>
  )
}

function ReviewSection({ children, icon, title, variant = '' }) {
  const className = [
    'create-game-review-section',
    variant ? `create-game-review-section--${variant}` : '',
  ].filter(Boolean).join(' ')

  return (
    <section className={className}>
      <header className="create-game-review-section__heading">
        <span aria-hidden="true">{icon}</span>
        <h3>{title}</h3>
      </header>
      <div className="create-game-review-section__rows">
        {children}
      </div>
    </section>
  )
}

function ReviewFact({ label, value }) {
  return (
    <div className="create-game-review-fact">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  )
}

function ReviewItem({ label, value, valueVariant = '', variant = '' }) {
  const className = [
    'create-game-review-item',
    variant ? `create-game-review-item--${variant}` : '',
    valueVariant ? `create-game-review-item--${valueVariant}` : '',
  ].filter(Boolean).join(' ')

  return (
    <div className={className}>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  )
}

function formatHostPaymentReview(form) {
  const hostPayment = formatHostPaymentMethods(form.paymentMethods)

  if (hostPayment !== 'Not added') {
    return hostPayment
  }

  if (Number(form.price) === 0) {
    return 'No player payment needed.'
  }

  return hostPayment
}

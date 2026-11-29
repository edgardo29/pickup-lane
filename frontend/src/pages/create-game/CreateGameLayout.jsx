import { Link } from 'react-router-dom'
import { ArrowLeftIcon } from '../../components/AuthIcons.jsx'
import { AppPageHeader, AppPageShell } from '../../components/app/index.js'
import { FormErrorMessage } from '../../components/FormErrorMessage.jsx'
import { DiscardModal } from './CreateGameControls.jsx'
import { EmailVerificationBlocker } from '../../features/email-verification/EmailVerificationBlocker.jsx'
import { CreateGamePreview } from './CreateGamePreview.jsx'
import { CreateGameSkeleton } from './CreateGameSkeleton.jsx'
import { BasicsStep, LocationStep, NotesStep, ReviewStep, StepRail } from './CreateGameSteps.jsx'
import { steps } from './createGameData.js'

// Staff restricted this account's hosting; existing games stay manageable.
function HostingRestrictedNotice() {
  return (
    <section className="create-game-restriction">
      <h2>Hosting is restricted</h2>
      <p>
        Your account can't publish a new community game. Games you already host stay
        manageable from My Games.
      </p>
      <Link className="create-game-restriction__link" to="/my-games">Go to My Games</Link>
    </section>
  )
}

export function CreateGameLayout({
  activeStep,
  currentUser,
  form,
  isEditMode,
  isWaitingForUser,
  loadError,
  onBack,
  onCancel,
  onCheckPendingPublish,
  onCloseDiscard,
  onDiscard,
  onNext,
  onPublish,
  onRecheckSavedCards,
  onReloadContext,
  onRetryPublishFee,
  onSendVerification,
  onUpdateField,
  paymentMethod,
  pendingAttemptId,
  publishError,
  publishFee,
  review,
  savedCardsCheck,
  shouldBlockForEmailVerification,
  showDiscardModal,
  status,
  stepError,
  verificationCooldownSeconds,
  verificationError,
  verificationNotice,
  verificationStatus,
  visibleUser,
}) {
  return (
    <AppPageShell className="create-game-page" mainClassName="create-game-shell">
        {isWaitingForUser ? (
          <CreateGameSkeleton isEditMode={isEditMode} />
        ) : (
          <>
            <AppPageHeader
              title={isEditMode ? 'Edit Game' : 'Create Game'}
              subtitle={
                isEditMode
                  ? 'Update your community game details.'
                  : 'Post a community game for players to join.'
              }
              actions={
                isEditMode ? (
                  <button className="create-game-header-back" type="button" onClick={onBack} aria-label="Go back">
                    <ArrowLeftIcon />
                  </button>
                ) : null
              }
            />

            <StepRail activeStep={activeStep} />

            <FormErrorMessage>{loadError}</FormErrorMessage>
            {loadError && !isEditMode && (
              <button className="create-game-secondary" type="button" onClick={onReloadContext}>
                Retry
              </button>
            )}

            {shouldBlockForEmailVerification ? (
              <EmailVerificationBlocker
                cooldownSeconds={verificationCooldownSeconds}
                error={verificationError}
                isEditMode={isEditMode}
                notice={verificationNotice}
                status={verificationStatus}
                onSend={onSendVerification}
              />
            ) : !isEditMode && visibleUser?.hosting_status === 'restricted' ? (
              <HostingRestrictedNotice />
            ) : visibleUser && !loadError ? (
              <section className="create-game-layout">
                <div className="create-game-panel">
                  {activeStep === 1 && <BasicsStep form={form} updateField={onUpdateField} />}
                  {activeStep === 2 && <LocationStep form={form} updateField={onUpdateField} />}
                  {activeStep === 3 && <NotesStep form={form} updateField={onUpdateField} />}
                  {activeStep === 4 && (
                    <ReviewStep
                      form={form}
                      isEditMode={isEditMode}
                      onCheckCardsAgain={onRecheckSavedCards}
                      onRetryPublishFee={onRetryPublishFee}
                      paymentMethod={paymentMethod}
                      publishError={publishError}
                      publishFee={publishFee}
                      review={review}
                      savedCardsCheck={savedCardsCheck}
                    />
                  )}

                  <FormErrorMessage>{stepError}</FormErrorMessage>

                  <div className="create-game-actions">
                    <button className="create-game-cancel" type="button" onClick={onCancel}>
                      Cancel
                    </button>
                    <div className="create-game-actions__right">
                      {activeStep > 1 && (
                        <button className="create-game-secondary" type="button" onClick={onBack}>
                          Back
                        </button>
                      )}
                      {activeStep === steps.length && pendingAttemptId ? (
                        <button
                          className="create-game-primary create-game-primary--publish"
                          disabled={status === 'publishing'}
                          type="button"
                          onClick={onCheckPendingPublish}
                        >
                          {status === 'publishing' ? 'Checking...' : 'Check again'}
                        </button>
                      ) : activeStep < steps.length ? (
                        <button className="create-game-primary" type="button" onClick={onNext}>
                          <span className="create-game-primary__label-full">Next: {steps[activeStep].label}</span>
                          <span className="create-game-primary__label-short">Next</span>
                          <span aria-hidden="true">→</span>
                        </button>
                      ) : (
                        <button
                          className="create-game-primary create-game-primary--publish"
                          // A new game publishes only for a fee the server has verified.
                          disabled={
                            !currentUser ||
                            status === 'publishing' ||
                            (!isEditMode && publishFee.status !== 'ready') ||
                            (!isEditMode && publishFee.amountCents > 0 && !paymentMethod)
                          }
                          type="button"
                          onClick={onPublish}
                        >
                          {status === 'publishing'
                            ? isEditMode
                              ? 'Saving...'
                              : 'Publishing...'
                            : isEditMode
                              ? 'Save Changes'
                              : 'Publish Game'}
                          <span aria-hidden="true">→</span>
                        </button>
                      )}
                    </div>
                  </div>
                </div>

                <CreateGamePreview
                  activeStep={activeStep}
                  form={form}
                  review={review}
                />
              </section>
            ) : null}
          </>
        )}

      {showDiscardModal && (
        <DiscardModal isEditMode={isEditMode} onClose={onCloseDiscard} onDiscard={onDiscard} />
      )}
    </AppPageShell>
  )
}

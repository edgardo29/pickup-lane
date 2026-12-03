import { Link } from 'react-router-dom'
import { BadgePlus } from 'lucide-react'
import { FormErrorMessage } from '../../../../components/FormErrorMessage.jsx'
import AdminWorkspaceLayout from '../../shared/AdminWorkspaceLayout.jsx'
import AdminCreateOfficialGamePreview from './AdminCreateOfficialGamePreview.jsx'
import AdminCreateOfficialGameReviewStep from './AdminCreateOfficialGameReviewStep.jsx'
import AdminCreateOfficialGameRulesStep from './AdminCreateOfficialGameRulesStep.jsx'
import AdminCreateOfficialGameScheduleStep from './AdminCreateOfficialGameScheduleStep.jsx'
import AdminCreateOfficialGameStepRail from './AdminCreateOfficialGameStepRail.jsx'
import AdminCreateOfficialGameVenueStep from './AdminCreateOfficialGameVenueStep.jsx'
import { adminCreateOfficialGameSteps } from './adminCreateOfficialGameData.js'

function AdminCreateOfficialGameLayout({
  activeStep,
  canAddPhotos,
  createdGameId,
  form,
  onBack,
  onCancel,
  onCreate,
  onNext,
  onPhotoAdd,
  onPhotoRemove,
  onSearchVenues,
  onUpdateField,
  onVenueModeChange,
  onVenueSelect,
  pageError,
  photoError,
  photoUploadError,
  photos,
  savedPhotos,
  saveState,
  stepError,
}) {
  const isLastStep = activeStep === adminCreateOfficialGameSteps.length
  const isSaving = (
    saveState === 'checking_photos'
    || saveState === 'saving'
    || saveState === 'uploading'
  )

  return (
    <AdminWorkspaceLayout
      breadcrumbs={['Admin', 'Games', 'Create Official Game']}
      description="Configure and publish a new Pickup Lane official game."
      icon={BadgePlus}
      title="Create Official Game"
    >
      <div className="admin-create-flow">
        <AdminCreateOfficialGameStepRail activeStep={activeStep} />

        <section className="admin-create-layout">
          <div className="admin-create-panel">
            {activeStep !== 4 && <FormErrorMessage>{pageError}</FormErrorMessage>}

            {activeStep === 1 && (
              <AdminCreateOfficialGameScheduleStep form={form} updateField={onUpdateField} />
            )}
            {activeStep === 2 && (
              <AdminCreateOfficialGameVenueStep
                canAddPhotos={canAddPhotos}
                form={form}
                photoError={photoError}
                photos={photos}
                savedPhotos={savedPhotos}
                updateField={onUpdateField}
                onPhotoAdd={onPhotoAdd}
                onPhotoRemove={onPhotoRemove}
                onSearchVenues={onSearchVenues}
                onVenueModeChange={onVenueModeChange}
                onVenueSelect={onVenueSelect}
              />
            )}
            {activeStep === 3 && (
              <AdminCreateOfficialGameRulesStep form={form} updateField={onUpdateField} />
            )}
            {activeStep === 4 && (
              <AdminCreateOfficialGameReviewStep
                form={form}
                photos={photos}
                publishError={pageError}
              />
            )}

            <FormErrorMessage>{stepError}</FormErrorMessage>

            {createdGameId && (
              <div className="admin-create-created-game" role="alert">
                <p>
                  The official game was created, but a venue photo could not be
                  uploaded. {photoUploadError}
                </p>
                <Link
                  className="admin-create-primary"
                  to={`/admin/official-games/${createdGameId}`}
                >
                  Open game
                </Link>
              </div>
            )}

            <div className="admin-create-actions">
              <button className="admin-create-cancel" type="button" onClick={onCancel}>
                Cancel
              </button>
              {!createdGameId && (
                <div className="admin-create-actions__right">
                  {activeStep > 1 && (
                    <button className="admin-create-secondary" type="button" onClick={onBack}>
                      Back
                    </button>
                  )}
                  {isLastStep ? (
                    <button
                      className="admin-create-primary admin-create-primary--publish"
                      disabled={isSaving}
                      type="button"
                      onClick={onCreate}
                    >
                      <span>{isSaving ? 'Creating Game...' : 'Create Official Game'}</span>
                      <span aria-hidden="true">→</span>
                    </button>
                  ) : (
                    <button className="admin-create-primary" type="button" onClick={onNext}>
                      <span className="admin-create-primary__label-full">
                        Next: {adminCreateOfficialGameSteps[activeStep].label}
                      </span>
                      <span className="admin-create-primary__label-short">Next</span>
                      <span aria-hidden="true">→</span>
                    </button>
                  )}
                </div>
              )}
            </div>
          </div>

          <AdminCreateOfficialGamePreview activeStep={activeStep} form={form} />
        </section>
      </div>
    </AdminWorkspaceLayout>
  )
}

export default AdminCreateOfficialGameLayout

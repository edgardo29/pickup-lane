import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth.js'
import { RequireAppUser } from '../../routes/RouteGuards.jsx'
import { AppPageHeader } from '../../components/app/index.js'
import { ProfileEditModal } from './ProfileEditModal.jsx'
import { ProfileHero } from './ProfileHero.jsx'
import { ProfileShell } from './ProfileShell.jsx'
import { ProfileSkeleton } from './ProfileSkeleton.jsx'
import { ProfileState } from './ProfileState.jsx'
import { ProfileStats } from './ProfileStats.jsx'
import SettingsContent from './SettingsContent.jsx'
import { useSettingsPageModel } from './useSettingsPageModel.jsx'

export function ProfilePage(props) {
  const { currentUser, isLoading } = useAuth()
  const [signOutOwner, setSignOutOwner] = useState('')
  if (signOutOwner && currentUser && signOutOwner !== currentUser.uid) setSignOutOwner('')
  if (signOutOwner && !currentUser && !isLoading) return <Navigate to="/" replace />
  return <RequireAppUser><ProfileAccountPage key={currentUser?.uid || 'signed-out'}
    {...props} onSignOutStart={setSignOutOwner} /></RequireAppUser>
}

function ProfileAccountPage({ isEditProfileOpen = false, onSignOutStart }) {
  const navigate = useNavigate()
  const [isLocalEditOpen, setIsLocalEditOpen] = useState(false)
  const profilePage = useSettingsPageModel({ onSignOutStart })
  const isEditOpen = isEditProfileOpen || isLocalEditOpen
  const openEditProfile = () => { profilePage.clearFeedback(); setIsLocalEditOpen(true) }
  const closeEditProfile = () => {
    if (isEditProfileOpen) {
      navigate('/profile', { replace: true })
      return
    }

    setIsLocalEditOpen(false)
  }
  const handleEditProfileSaved = (savedProfile) => {
    profilePage.handleProfileSaved(savedProfile)
    closeEditProfile()
  }

  if (profilePage.status === 'loading') {
    return (
      <ProfileShell>
        <ProfileSkeleton />
      </ProfileShell>
    )
  }

  if (profilePage.status !== 'success') {
    return <ProfileShell state={<ProfileState title="Could not load profile" message={profilePage.error} />} />
  }

  return (
    <ProfileShell>
      <AppPageHeader title="Profile" subtitle="Manage your profile, preferences, and account." />
      <div className="profile-hub">
        <section className="profile-overview-card">
          <ProfileHero
            currentUser={profilePage.currentUser}
            gameCreditBalance={profilePage.gameCreditBalance}
            onEditProfile={openEditProfile}
            settings={profilePage.settings}
          />
          <ProfileStats stats={profilePage.stats} />
        </section>
        {profilePage.statusMessage && <p role="status" aria-label="Profile updates">{profilePage.statusMessage}</p>}
        {profilePage.logoutError && <p role="alert">{profilePage.logoutError}</p>}
        <SettingsContent {...profilePage} />
      </div>
      {isEditOpen && (
        <ProfileEditModal
          currentUser={profilePage.currentUser}
          firebaseUser={profilePage.firebaseUser}
          onClose={closeEditProfile}
          onSaved={handleEditProfileSaved}
          settings={profilePage.settings}
        />
      )}
    </ProfileShell>
  )
}

import { apiRequest } from '../../lib/apiClient.js'
import { listUserPaymentMethods } from '../../lib/paymentMethodsApi.js'

export async function patchHostEditGame(firebaseUser, gameId, payload) {
  if (!firebaseUser) {
    throw new Error('Sign in to edit this game.')
  }

  return apiRequest(`/games/${gameId}/host-edit`, {
    method: 'PATCH',
    headers: {
      Authorization: `Bearer ${await firebaseUser.getIdToken()}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })
}

export async function upsertHostCommunityGameDetails(firebaseUser, gameId, payload) {
  if (!firebaseUser) {
    throw new Error('Sign in to edit this game.')
  }

  return apiRequest(`/community-game-details/games/${gameId}/host-edit`, {
    method: 'PUT',
    headers: {
      Authorization: `Bearer ${await firebaseUser.getIdToken()}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })
}

export async function publishCommunityGame(firebaseUser, payload) {
  if (!firebaseUser) {
    throw new Error('Sign in to publish a game.')
  }

  return apiRequest('/community-games/publish', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${await firebaseUser.getIdToken()}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  })
}

export async function getCommunityPublishAttempt(firebaseUser, attemptId) {
  if (!firebaseUser) {
    throw new Error('Sign in to view this publish attempt.')
  }

  return apiRequest(`/community-games/publish-attempts/${attemptId}`, {
    headers: {
      Authorization: `Bearer ${await firebaseUser.getIdToken()}`,
    },
  })
}

export async function loadEditableGame(firebaseUser, gameId, appUserId) {
  if (!firebaseUser) {
    throw new Error('Sign in to edit this game.')
  }

  const authHeaders = { Authorization: `Bearer ${await firebaseUser.getIdToken()}` }
  // Sent signed in, so the host can open a game staff have hidden from the public.
  const game = await apiRequest(`/games/${gameId}`, { headers: authHeaders })
  // The server also refuses these saves; the page should not offer the form.
  if (game.game_type !== 'community' || game.host_user_id !== appUserId) {
    throw new Error('Only the host of a community game can edit it.')
  }
  // The venue supplies the full address, including the ZIP code; without it the
  // form would open with a blank location, so a failed load stops the page.
  const venue = await apiRequest(`/venues/${game.venue_id}`)
  const communityDetails = await apiRequest(
    `/community-game-details/games/${gameId}/host-edit`,
    { headers: authHeaders },
  )
    .catch((error) => {
      if (error?.status === 404) {
        return null
      }
      throw error
    })
  return { communityDetails, game, venue }
}

// The fee the host's next publication costs, checked by the server.
export async function loadCommunityPublishFee(firebaseUser) {
  if (!firebaseUser) {
    throw new Error('Sign in to publish a game.')
  }

  return apiRequest('/community-games/publish-fee', {
    headers: {
      Authorization: `Bearer ${await firebaseUser.getIdToken()}`,
    },
  })
}

// A failure is reported, not treated as an account without saved cards.
export async function loadUserPaymentMethods(firebaseUser) {
  if (!firebaseUser) {
    throw new Error('Sign in to publish a game.')
  }

  return listUserPaymentMethods(firebaseUser)
}

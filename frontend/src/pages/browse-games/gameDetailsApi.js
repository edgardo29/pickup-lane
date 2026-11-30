import { ApiRequestError, apiRequest } from '../../lib/apiClient.js'
import { canUseGameChat } from './gameDetailsSelectors.js'
import { buildChatMessagesPath, getChatAuthHeaders } from './gameDetailsChat.js'

export async function loadGameDetails({ appUser, firebaseUser, gameId }) {
  const authHeaders = firebaseUser ? await getChatAuthHeaders(firebaseUser) : {}
  const game = await apiRequest(`/games/${gameId}`, { headers: authHeaders })

  const [gameImages, venueImages, participants, venue] = await Promise.all([
    apiRequest(`/game-images?game_id=${gameId}&image_status=active`).catch(() => []),
    game.game_type === 'official'
      ? apiRequest(`/venue-images?venue_id=${game.venue_id}`).catch(() => [])
      : Promise.resolve([]),
    firebaseUser ? loadParticipantsForDetail(gameId, authHeaders) : Promise.resolve([]),
    apiRequest(`/venues/${game.venue_id}`).catch(() => null),
  ])
  const displayImages =
    game.game_type === 'official' && gameImages.length === 0 ? venueImages : gameImages
  const communityGameDetails = game.game_type === 'community'
    ? await apiRequest(`/community-game-details?game_id=${gameId}`, { headers: authHeaders })
      .then((details) => details[0] || null)
      .catch(() => null)
    : null
  const canLoadChat = canUseGameChat(game, participants, appUser)
  let activeChat = null
  let chatMessages = []

  if (game.is_chat_enabled && canLoadChat && firebaseUser) {
    activeChat = await getOrCreateGameChat(gameId, firebaseUser).catch(() => null)

    if (activeChat) {
      chatMessages = await loadVisibleChatMessages(activeChat.id, firebaseUser).catch(() => [])
    }
  }

  return {
    activeChat,
    chatMessages,
    communityGameDetails,
    game,
    gameImages: displayImages,
    hasUnreadChat: Boolean(activeChat?.unread_count),
    participants,
    venue,
  }
}

export async function refreshGameParticipants(gameId, firebaseUser) {
  const authHeaders = firebaseUser ? await getChatAuthHeaders(firebaseUser) : {}
  const [participants, game] = await Promise.all([
    firebaseUser ? loadParticipantsForDetail(gameId, authHeaders) : Promise.resolve([]),
    apiRequest(`/games/${gameId}`, { headers: authHeaders }),
  ])

  return { game, participants }
}

export async function cancelGame(gameId, firebaseUser) {
  return apiRequest(`/games/${gameId}/cancel`, {
    method: 'POST',
    headers: {
      ...(await getChatAuthHeaders(firebaseUser)),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({}),
  })
}

// reliefChoice is how the player takes back what they paid, when leaving a
// paid official game 24 or more hours before start.
export async function leaveGame(gameId, firebaseUser, reliefChoice = '') {
  return apiRequest(`/games/${gameId}/leave`, {
    method: 'POST',
    headers: {
      ...(await getChatAuthHeaders(firebaseUser)),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(reliefChoice ? { relief_choice: reliefChoice } : {}),
  })
}

export async function addHostGuests(gameId, firebaseUser, guestCount) {
  return apiRequest(`/games/${gameId}/guests/add`, {
    method: 'POST',
    headers: {
      ...(await getChatAuthHeaders(firebaseUser)),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ guest_count: guestCount }),
  })
}

export async function removeGameGuests(gameId, firebaseUser, removeCount, reliefChoice = '') {
  return apiRequest(`/games/${gameId}/guests/remove`, {
    method: 'POST',
    headers: {
      ...(await getChatAuthHeaders(firebaseUser)),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      remove_count: removeCount,
      ...(reliefChoice ? { relief_choice: reliefChoice } : {}),
    }),
  })
}

export async function openGameChat({ activeChat, firebaseUser, gameId }) {
  const chat = activeChat?.id
    ? activeChat
    : await getOrCreateGameChat(gameId, firebaseUser)
  const messages = await loadVisibleChatMessages(chat.id, firebaseUser).catch(() => [])

  await markGameChatRead(chat.id, firebaseUser)

  return { chat, messages }
}

export async function getGameChatReadState(chatId, firebaseUser) {
  return apiRequest(`/game-chats/${chatId}/read-state`, {
    headers: await getChatAuthHeaders(firebaseUser),
  })
}

export async function loadVisibleChatMessages(chatId, firebaseUser, afterCreatedAt = '') {
  return apiRequest(
    buildChatMessagesPath(chatId, afterCreatedAt),
    { headers: await getChatAuthHeaders(firebaseUser) },
  )
}

export async function markGameChatRead(chatId, firebaseUser) {
  return apiRequest(`/game-chats/${chatId}/read`, {
    method: 'POST',
    headers: {
      ...(await getChatAuthHeaders(firebaseUser)),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({}),
  })
}

export async function sendGameChatMessage(chatId, firebaseUser, messageBody) {
  return apiRequest('/chat-messages', {
    method: 'POST',
    headers: {
      ...(await getChatAuthHeaders(firebaseUser)),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      chat_id: chatId,
      message_body: messageBody,
    }),
  })
}

async function getOrCreateGameChat(gameId, firebaseUser) {
  return apiRequest(`/game-chats/for-game/${gameId}`, {
    method: 'POST',
    headers: {
      ...(await getChatAuthHeaders(firebaseUser)),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({}),
  })
}

// The player list is for signed-in visitors; signed-out visitors get the
// roster totals from the game's roster_counts instead.
async function loadParticipantsForDetail(gameId, authHeaders) {
  try {
    return await apiRequest(`/games/${gameId}/participants`, { headers: authHeaders })
  } catch (error) {
    if (error instanceof ApiRequestError && error.status === 404) {
      return []
    }

    throw error
  }
}

export async function loadGameChangeReview(gameId, firebaseUser) {
  return apiRequest(`/games/${gameId}/change-review`, {
    headers: await getChatAuthHeaders(firebaseUser),
  })
}

export async function requestGameChangeRemoval(gameId, firebaseUser, reliefChoice) {
  return apiRequest(`/games/${gameId}/change-removal-requests`, {
    method: 'POST',
    headers: {
      ...(await getChatAuthHeaders(firebaseUser)),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ relief_choice: reliefChoice }),
  })
}

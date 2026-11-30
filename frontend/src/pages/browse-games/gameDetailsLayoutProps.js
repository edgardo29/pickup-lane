import { getUserDisplayName } from './gameUserSelectors.js'
import { GUEST_JOIN_MESSAGE } from './gameDetailsConstants.js'
import { GAME_CHAT_MESSAGE_MAX_LENGTH } from './gameDetailsConstants.js'

export function buildGameDetailsLayoutProps({
  actions,
  changeReview,
  activeImageIndex,
  activePlayerTab,
  chatDraft,
  chatError,
  chatMessages,
  chatSenderNames,
  closeChat,
  currentGuestCount,
  currentParticipant,
  currentUser,
  game,
  handleOpenChat,
  handleSendChatMessage,
  hasUnreadChat,
  images,
  isAddingHostGuest,
  isCancelGameModalOpen,
  isCancellingGame,
  isChatOpen,
  isHostGuestModalOpen,
  isLeaveModalOpen,
  isLeaving,
  isPlayerListOpen,
  isSendingChatMessage,
  isUpdatingGuests,
  joinNotice,
  latestChatMessage,
  navigate,
  participantSummary,
  setActiveImageIndex,
  setActivePlayerTab,
  setChatDraft,
  setIsCancelGameModalOpen,
  setIsHostGuestModalOpen,
  setIsLeaveModalOpen,
  setIsPlayerListOpen,
  setJoinNotice,
  shareCopied,
  viewModel,
}) {
  if (!viewModel) {
    return null
  }

  return {
    ...viewModel,
    changeReview,
    activeImageIndex,
    activePlayerTab,
    chatDraft,
    chatError,
    chatMessageMaxLength: GAME_CHAT_MESSAGE_MAX_LENGTH,
    chatMessages,
    chatSenderNames,
    currentGuestCount,
    currentParticipant,
    currentUser,
    currentUserName: getUserDisplayName(currentUser),
    game,
    guestJoinMessage: GUEST_JOIN_MESSAGE,
    hasUnreadChat,
    images,
    isAddingHostGuest,
    isCancelGameModalOpen,
    isCancellingGame,
    isChatOpen,
    isHostGuestModalOpen,
    isLeaveModalOpen,
    isLeaving,
    isPlayerListOpen,
    isSendingChatMessage,
    isUpdatingGuests,
    joinNotice,
    latestChatMessage,
    onAddBookingGuests: actions.handleAddBookingGuests,
    onBackToGames: () => navigate('/games'),
    onCancelGame: actions.handleCancelGame,
    onChangeChatDraft: setChatDraft,
    onCloseCancelGameModal: () => setIsCancelGameModalOpen(false),
    onCloseChat: closeChat,
    onCloseHostGuestModal: () => setIsHostGuestModalOpen(false),
    onCloseLeaveModal: () => setIsLeaveModalOpen(false),
    onClosePlayerList: () => setIsPlayerListOpen(false),
    onJoin: actions.handleJoinIntent,
    onLeaveGame: actions.handleLeaveGame,
    onNextImage: actions.handleNextImage,
    onOpenCancelGameModal: () => {
      if (viewModel.cancelGameAdminPath) {
        navigate(viewModel.cancelGameAdminPath)
        return
      }

      setJoinNotice('')
      setIsCancelGameModalOpen(true)
    },
    onOpenChat: handleOpenChat,
    // An open dialog shows only its own action's error, so start it clear.
    onOpenHostGuestModal: () => {
      setJoinNotice('')
      setIsHostGuestModalOpen(true)
    },
    onOpenLeaveModal: () => {
      setJoinNotice('')
      setIsLeaveModalOpen(true)
    },
    onOpenPlayerList: () => setIsPlayerListOpen(true),
    onPreviousImage: actions.handlePreviousImage,
    onRemoveGuests: actions.handleRemoveGuests,
    onSaveHostGuestCount: actions.handleSaveHostGuestCount,
    onSelectImage: setActiveImageIndex,
    onSelectPlayerTab: setActivePlayerTab,
    onSendChatMessage: handleSendChatMessage,
    onShare: actions.handleShareGame,
    participantSummary,
    shareCopied,
  }
}

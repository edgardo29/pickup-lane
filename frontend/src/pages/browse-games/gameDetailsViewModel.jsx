import {
  GameDateIcon,
  GameDurationIcon,
  GameEnvironmentIcon,
  GameFormatIcon,
  GameIndoorIcon,
  GameOutdoorIcon,
  GamePlayerGroupIcon,
  GameSkillIcon,
  GameTimeIcon,
} from '../../components/GameFactIcons.jsx'
import {
  buildMapsUrl,
  formatDate,
  formatEnvironment,
  formatGamePlayerGroup,
  formatHeroLocation,
  formatPrice,
  formatSkillLevel,
  formatTimeRange,
  formatVenueAddress,
  getDurationLabel,
} from './browseGameFormatters.js'
import {
  buildRuleItems,
  canUseGameChat,
  getJoinLabel,
  getVisibleHostPaymentMethods,
} from './gameDetailsSelectors.js'

const JOIN_WINDOW_MINUTES = 5
const REFUND_CUTOFF_HOURS = 24

export function buildGameDetailsViewModel({
  canStaffCancelGame = false,
  communityGameDetails,
  currentGuestCount,
  currentParticipant,
  currentUser,
  game,
  isJoining,
  nowMs,
  participantSummary,
  participants,
  venue,
}) {
  const title = game.title || `${game.venue_name_snapshot || 'Pickup'} Game`
  const venueName = game.venue_name_snapshot || venue?.name || 'Pickup Lane'
  const city = game.city_snapshot || venue?.city || 'Chicago'
  const state = game.state_snapshot || venue?.state
  const heroLocation = formatHeroLocation(
    venueName,
    game.neighborhood_snapshot || venue?.neighborhood,
    city,
    state,
    { includeVenue: false },
  )
  const isCancelledGame = game.game_status === 'cancelled'
  const isPausedGame = game.game_type === 'community' && game.join_enforcement_status === 'paused'
  const gameToneLabel = isCancelledGame
    ? 'Cancelled'
    : game.game_type === 'community'
      ? 'Community Game'
      : 'Official Game'
  const dateLabel = formatDate(game.starts_at)
  const timeLabel = formatTimeRange(game.starts_at, game.ends_at)
  const durationLabel = getDurationLabel(game.starts_at, game.ends_at)
  const environmentLabel = formatEnvironment(game.environment_type)
  const EnvironmentIcon =
    game.environment_type === 'outdoor'
      ? GameOutdoorIcon
      : game.environment_type === 'indoor'
        ? GameIndoorIcon
        : GameEnvironmentIcon
  const playerGroupLabel = formatGamePlayerGroup(game.game_player_group)
  const skillLevelLabel = formatSkillLevel(game.skill_level)
  const price = formatPrice(game.price_per_player_cents, game.currency)
  const facts = [
    { icon: <GameDateIcon />, label: dateLabel },
    { icon: <GameTimeIcon />, label: timeLabel },
    { icon: <GameDurationIcon />, label: durationLabel },
    { icon: <EnvironmentIcon />, label: environmentLabel },
    { icon: <GameFormatIcon />, label: game.format_label || 'Pickup' },
    { icon: <GamePlayerGroupIcon />, label: playerGroupLabel || 'Coed' },
    { icon: <GameSkillIcon />, label: skillLevelLabel || 'Any Skill' },
  ]
  const venueAddress = formatVenueAddress(game, venue, { avoidDuplicateLocality: true })
  const mapsUrl = buildMapsUrl(venue, venueAddress)
  const aboutText = typeof game.description === 'string' ? game.description.trim() : ''
  const hostRulesText = typeof game.custom_rules_text === 'string' ? game.custom_rules_text.trim() : ''
  const hostPaymentMethods = getVisibleHostPaymentMethods(game, communityGameDetails)
  const parkingNote = game.parking_notes || ''
  const ruleItems = buildRuleItems(game)
  const scheduledStartMs = new Date(game.starts_at).getTime()
  const isGameStarted = nowMs !== null && nowMs >= scheduledStartMs
  const canShowEditGame =
    game.game_type === 'community' &&
    currentUser?.id === game.host_user_id &&
    game.game_status === 'active'
  const canEditGame = canShowEditGame && !isGameStarted
  const isHost = currentUser?.id && currentUser.id === game.host_user_id
  const isCommunityHost = game.game_type === 'community' && Boolean(isHost)
  // Only the community host cancels here; staff cancel from the game's admin
  // workflow, which confirms their identity.
  const cancelGameAdminPath = !isCommunityHost && canStaffCancelGame
    ? `/admin/${game.game_type === 'official' ? 'official' : 'community'}-games/${game.id}`
    : ''
  const canShowCancelGame =
    game.game_status === 'active' &&
    (isCommunityHost || Boolean(cancelGameAdminPath))
  const canCancelGame = canShowCancelGame && !isGameStarted
  const canOpenGameChat = canUseGameChat(game, participants, currentUser)
  const hostGuestMax = game.allow_guests ? game.host_guest_max || 0 : 0
  const hostGuestAddSlots = Math.max(
    Math.min(hostGuestMax - currentGuestCount, participantSummary.spotsLeft),
    0,
  )
  const isJoinWindowClosed =
    nowMs !== null &&
    nowMs >= scheduledStartMs + JOIN_WINDOW_MINUTES * 60 * 1000
  const isGameClosed =
    game.game_status !== 'active' ||
    isJoinWindowClosed
  // A suspended player keeps existing bookings and hosted games but cannot
  // join or add guests through checkout.
  const isSuspendedUser = currentUser?.account_status === 'suspended'
  const playerGuestMax = game.allow_guests ? game.max_guests_per_booking || 0 : 0
  // An official game's host is a confirmed player with a role and keeps the
  // player controls; only a community host manages the game instead.
  const isConfirmedPlayer =
    Boolean(currentParticipant) &&
    !isCommunityHost &&
    currentParticipant.participant_status === 'confirmed'
  const canShowBookingGuestAction = isConfirmedPlayer && playerGuestMax > 0
  // Game Details, Section 4.3: the server says when leaving would return this
  // player's money; the time check keeps an open page right as start nears.
  const requiresReturnChoice =
    isConfirmedPlayer &&
    game.viewer_leaving_returns_money === true &&
    nowMs !== null &&
    scheduledStartMs - nowMs >= REFUND_CUTOFF_HOURS * 60 * 60 * 1000
  const bookingGuestAddSlots = canShowBookingGuestAction
    ? Math.max(Math.min(playerGuestMax - currentGuestCount, participantSummary.spotsLeft), 0)
    : 0
  const canAddBookingGuests =
    canShowBookingGuestAction && !isGameClosed && !isPausedGame && !isSuspendedUser && bookingGuestAddSlots > 0
  const joinLabel = getJoinLabel({
    currentParticipant,
    gameStatus: game.game_status,
    isJoinWindowClosed,
    isCancelledGame,
    isGameClosed,
    isHost,
    isJoining,
    isPaused: isPausedGame,
    isSuspended: isSuspendedUser,
    participantSummary,
    waitlistEnabled: game.waitlist_enabled,
  })
  // A full game takes no new party unless its waitlist is on.
  const isFullWithoutWaitlist = joinLabel === 'Game Full'
  const isJoinDisabled = Boolean(
    isHost ||
      currentParticipant ||
      isGameClosed ||
      isPausedGame ||
      isJoining ||
      isSuspendedUser ||
      isFullWithoutWaitlist,
  )
  const isClosedJoinStatus =
    isJoinDisabled &&
    ['Cancelled', 'Completed', 'Join Closed', 'Game Closed', 'Game Full', 'Joining Temporarily Paused'].includes(joinLabel)
  const mobileActionCount = [
    canShowEditGame,
    isCommunityHost && hostGuestMax > 0,
    currentParticipant && !isCommunityHost && !isJoinWindowClosed,
    canShowCancelGame,
    true,
  ].filter(Boolean).length

  return {
    aboutText,
    bookingGuestAddSlots,
    canAddBookingGuests,
    canCancelGame,
    canEditGame,
    canOpenGameChat,
    cancelGameAdminPath,
    canShowCancelGame,
    canShowEditGame,
    facts,
    gameToneLabel,
    heroLocation,
    hostGuestAddSlots,
    hostGuestMax,
    hostPaymentMethods,
    hostRulesText,
    isCancelledGame,
    isClosedJoinStatus,
    isCommunityHost,
    isGameClosed,
    isHost,
    isJoinDisabled,
    isJoinWindowClosed,
    isPausedGame,
    joinLabel,
    mapsUrl,
    mobileActionCount,
    parkingNote,
    playerGuestMax,
    requiresReturnChoice,
    price,
    ruleItems,
    title,
    venueAddress,
    venueName,
  }
}

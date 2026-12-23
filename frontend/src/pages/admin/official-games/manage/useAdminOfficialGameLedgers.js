import { useEffect, useState } from 'react'
import {
  getAdminOfficialGameMoney,
  listAdminOfficialGameBookings,
  listAdminOfficialGameWaitlist,
} from '../shared/adminOfficialGamesApi.js'
import { loadEveryAdminOfficialGameRow } from './adminOfficialGameRows.js'

const emptyMoneyLedger = {
  payments: [],
  refunds: [],
  credits: [],
  credit_usages: [],
}

// Each ledger is requested only while its tab is open, because opening the
// Bookings, Waitlist, or Money tab is what records the sensitive admin view.
export function useAdminOfficialGameLedgers({
  canViewMoneyData,
  currentUser,
  gameId,
  isAdminAccessLoading,
  openTab,
  tabOpenCount,
}) {
  const isBookingsTabOpen = openTab === 'bookings'
  const isWaitlistTabOpen = openTab === 'waitlist'
  const isMoneyTabOpen = openTab === 'money'
  const currentContextKey = currentUser ? `${currentUser.uid}:${gameId}` : ''
  const [bookings, setBookings] = useState([])
  const [bookingsContextKey, setBookingsContextKey] = useState('')
  const [bookingsError, setBookingsError] = useState('')
  const [bookingsLoadState, setBookingsLoadState] = useState('idle')
  const [bookingsRefreshCount, setBookingsRefreshCount] = useState(0)
  const [waitlistEntries, setWaitlistEntries] = useState([])
  const [waitlistContextKey, setWaitlistContextKey] = useState('')
  const [waitlistError, setWaitlistError] = useState('')
  const [waitlistLoadState, setWaitlistLoadState] = useState('idle')
  const [waitlistRefreshCount, setWaitlistRefreshCount] = useState(0)
  const [moneyLedger, setMoneyLedger] = useState(emptyMoneyLedger)
  const [moneyContextKey, setMoneyContextKey] = useState('')
  const [moneyError, setMoneyError] = useState('')
  const [moneyLoadState, setMoneyLoadState] = useState('idle')
  const [moneyRefreshCount, setMoneyRefreshCount] = useState(0)
  // A new tab opening or retry needs a new recorded view. Earlier data must
  // be hidden during that request, including the render before its Effect runs.
  const bookingsRequestKey = `${currentContextKey}:${tabOpenCount}:${bookingsRefreshCount}`
  const waitlistRequestKey = `${currentContextKey}:${tabOpenCount}:${waitlistRefreshCount}`
  const moneyRequestKey = `${currentContextKey}:${tabOpenCount}:${moneyRefreshCount}`

  useEffect(() => {
    if (isAdminAccessLoading || !currentUser) {
      return undefined
    }
    if (!canViewMoneyData || !isBookingsTabOpen) {
      return undefined
    }

    let isMounted = true
    async function loadBookings() {
      setBookings([])
      setBookingsError('')
      setBookingsLoadState('loading')

      try {
        const nextBookings = await loadEveryAdminOfficialGameRow(
          async (page) => {
            const answer = await listAdminOfficialGameBookings({
              firebaseUser: currentUser,
              gameId,
              ...page,
            })
            return answer.bookings
          },
        )
        if (!isMounted) {
          return
        }
        setBookingsContextKey(bookingsRequestKey)
        setBookings(nextBookings ?? [])
        setBookingsLoadState('ready')
      } catch (error) {
        if (!isMounted) {
          return
        }
        setBookingsContextKey(bookingsRequestKey)
        setBookings([])
        setBookingsError(error.message || 'Bookings could not be loaded.')
        setBookingsLoadState('error')
      }
    }

    loadBookings()

    return () => {
      isMounted = false
    }
  }, [
    bookingsRefreshCount,
    bookingsRequestKey,
    canViewMoneyData,
    currentContextKey,
    currentUser,
    gameId,
    isAdminAccessLoading,
    isBookingsTabOpen,
  ])

  useEffect(() => {
    if (isAdminAccessLoading || !currentUser) {
      return undefined
    }
    if (!canViewMoneyData || !isWaitlistTabOpen) {
      return undefined
    }

    let isMounted = true
    async function loadWaitlist() {
      setWaitlistEntries([])
      setWaitlistError('')
      setWaitlistLoadState('loading')

      try {
        const nextWaitlistEntries = await loadEveryAdminOfficialGameRow(
          async (page) => {
            const answer = await listAdminOfficialGameWaitlist({
              firebaseUser: currentUser,
              gameId,
              ...page,
            })
            return answer.waitlist_entries
          },
        )
        if (!isMounted) {
          return
        }
        setWaitlistContextKey(waitlistRequestKey)
        setWaitlistEntries(nextWaitlistEntries ?? [])
        setWaitlistLoadState('ready')
      } catch (error) {
        if (!isMounted) {
          return
        }
        setWaitlistContextKey(waitlistRequestKey)
        setWaitlistEntries([])
        setWaitlistError(error.message || 'Waitlist could not be loaded.')
        setWaitlistLoadState('error')
      }
    }

    loadWaitlist()

    return () => {
      isMounted = false
    }
  }, [
    canViewMoneyData,
    currentContextKey,
    currentUser,
    gameId,
    isAdminAccessLoading,
    isWaitlistTabOpen,
    waitlistRefreshCount,
    waitlistRequestKey,
  ])

  useEffect(() => {
    if (isAdminAccessLoading || !currentUser) {
      return undefined
    }
    if (!canViewMoneyData || !isMoneyTabOpen) {
      return undefined
    }

    let isMounted = true
    async function loadMoneyLedger() {
      setMoneyLedger(emptyMoneyLedger)
      setMoneyError('')
      setMoneyLoadState('loading')

      try {
        const nextMoneyLedger = {
          payments: [], refunds: [], credits: [], credit_usages: [],
        }
        let offset = 0
        while (isMounted) {
          const page = await getAdminOfficialGameMoney({
            firebaseUser: currentUser,
            gameId,
            offset,
          })
          for (const kind of Object.keys(nextMoneyLedger)) {
            nextMoneyLedger[kind].push(...(page[kind] ?? []))
          }
          if (page.next_offset == null) break
          if (page.next_offset <= offset) throw new Error('Money ledger could not be loaded.')
          offset = page.next_offset
        }
        if (!isMounted) {
          return
        }
        setMoneyContextKey(moneyRequestKey)
        setMoneyLedger(nextMoneyLedger)
        setMoneyLoadState('ready')
      } catch (error) {
        if (!isMounted) {
          return
        }
        setMoneyContextKey(moneyRequestKey)
        setMoneyLedger(emptyMoneyLedger)
        setMoneyError(error.message || 'Money ledger could not be loaded.')
        setMoneyLoadState('error')
      }
    }

    loadMoneyLedger()

    return () => {
      isMounted = false
    }
  }, [
    canViewMoneyData,
    currentContextKey,
    currentUser,
    gameId,
    isAdminAccessLoading,
    isMoneyTabOpen,
    moneyRefreshCount,
    moneyRequestKey,
  ])

  const canLoadCurrentContext = (
    canViewMoneyData
    && !isAdminAccessLoading
    && Boolean(currentUser)
  )
  const bookingsAreCurrent = bookingsContextKey === bookingsRequestKey
  const waitlistIsCurrent = waitlistContextKey === waitlistRequestKey
  const moneyIsCurrent = moneyContextKey === moneyRequestKey

  return {
    bookings: bookingsAreCurrent ? bookings : [],
    bookingsError: bookingsAreCurrent ? bookingsError : '',
    bookingsLoadState: bookingsAreCurrent
      ? bookingsLoadState
      : canLoadCurrentContext ? 'loading' : 'idle',
    moneyError: moneyIsCurrent ? moneyError : '',
    moneyLedger: moneyIsCurrent ? moneyLedger : emptyMoneyLedger,
    moneyLoadState: moneyIsCurrent
      ? moneyLoadState
      : canLoadCurrentContext ? 'loading' : 'idle',
    refreshAll: () => {
      setBookingsRefreshCount((count) => count + 1)
      setWaitlistRefreshCount((count) => count + 1)
      setMoneyRefreshCount((count) => count + 1)
    },
    retryBookings: () => setBookingsRefreshCount((count) => count + 1),
    retryMoney: () => setMoneyRefreshCount((count) => count + 1),
    retryWaitlist: () => setWaitlistRefreshCount((count) => count + 1),
    waitlistEntries: waitlistIsCurrent ? waitlistEntries : [],
    waitlistError: waitlistIsCurrent ? waitlistError : '',
    waitlistLoadState: waitlistIsCurrent
      ? waitlistLoadState
      : canLoadCurrentContext ? 'loading' : 'idle',
  }
}

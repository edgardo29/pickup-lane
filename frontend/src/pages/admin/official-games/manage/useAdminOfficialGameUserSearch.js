import { useEffect, useRef, useState } from 'react'

const USER_SEARCH_MIN_LENGTH = 3
const USER_SEARCH_DELAY_MS = 300

// Debounced user search for the Roster and Host panels. canSelectUser decides
// which results can be chosen, since adding a player and assigning a host
// have different eligibility.
export function useAdminOfficialGameUserSearch({
  canSelectUser,
  isEnabled,
  onSearchUsers,
}) {
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState([])
  const [searchState, setSearchState] = useState('idle')
  const [searchError, setSearchError] = useState('')
  const [selectedUser, setSelectedUser] = useState(null)
  const searchRequestIdRef = useRef(0)

  useEffect(() => {
    if (!isEnabled || !onSearchUsers) {
      return undefined
    }

    const query = searchQuery.trim()
    if (selectedUser && query === selectedUser.display_name) {
      return undefined
    }

    if (query.length < USER_SEARCH_MIN_LENGTH) {
      return undefined
    }

    const requestId = searchRequestIdRef.current + 1
    const abortController = new AbortController()
    searchRequestIdRef.current = requestId

    const timeoutId = window.setTimeout(async () => {
      setSearchState('loading')
      setSearchError('')

      try {
        const response = await onSearchUsers({
          query,
          signal: abortController.signal,
        })
        if (searchRequestIdRef.current !== requestId) {
          return
        }

        setSearchResults(response?.results ?? [])
        setSearchState('ready')
      } catch (error) {
        if (
          abortController.signal.aborted
          || error?.name === 'AbortError'
          || searchRequestIdRef.current !== requestId
        ) {
          return
        }

        setSearchResults([])
        setSearchError(error.message || 'User search failed.')
        setSearchState('error')
      }
    }, USER_SEARCH_DELAY_MS)

    return () => {
      window.clearTimeout(timeoutId)
      abortController.abort()
    }
  }, [isEnabled, onSearchUsers, searchQuery, selectedUser])

  function changeSearchQuery(nextQuery) {
    const shouldSearch =
      isEnabled
      && onSearchUsers
      && nextQuery.trim().length >= USER_SEARCH_MIN_LENGTH

    setSearchQuery(nextQuery)
    setSelectedUser(null)

    if (shouldSearch) {
      setSearchState('loading')
      setSearchError('')
      return
    }

    setSearchResults([])
    setSearchState('idle')
    setSearchError('')
  }

  function selectUser(user) {
    if (!canSelectUser(user)) {
      return
    }

    setSelectedUser(user)
    setSearchQuery(user.display_name)
    setSearchResults([])
    setSearchState('idle')
    setSearchError('')
  }

  function resetSearch() {
    setSelectedUser(null)
    setSearchQuery('')
    setSearchResults([])
    setSearchState('idle')
    setSearchError('')
  }

  const hasSearchQuery = searchQuery.trim().length >= USER_SEARCH_MIN_LENGTH
  const searchStatusMessage = !hasSearchQuery
    ? ''
    : searchState === 'loading'
      ? 'Searching...'
      : searchState === 'error'
        ? searchError
        : searchState === 'ready' && searchResults.length === 0
          ? 'No users found'
          : ''

  return {
    changeSearchQuery,
    resetSearch,
    searchQuery,
    searchResults,
    searchState,
    searchStatusMessage,
    selectedUser,
    selectUser,
  }
}

// Search saved venues and choose one before entering a new venue, so the same
// facility is not saved twice. Create Official Game uses it today; Create Game
// and Edit Game will use it next. The page supplies the search request.

import { useEffect, useState } from 'react'
import { FormErrorMessage } from '../../components/FormErrorMessage.jsx'
import { formatVenueAddress } from './venuePickerFormatters.js'
import './VenuePicker.css'

// The backend searches only three or more characters; the pause keeps the
// search from running on every keystroke.
const VENUE_SEARCH_MIN_LENGTH = 3
const VENUE_SEARCH_DELAY_MS = 300

function VenuePicker({ onCreateNew, onSelect, searchVenues }) {
  const [query, setQuery] = useState('')
  const [search, setSearch] = useState({ term: '', status: 'idle', venues: [], error: '' })
  const [retryCount, setRetryCount] = useState(0)
  const term = query.trim().replace(/\s+/g, ' ')
  const isSearchable = term.length >= VENUE_SEARCH_MIN_LENGTH

  useEffect(() => {
    if (!isSearchable) {
      return undefined
    }

    let isCurrent = true
    const timeoutId = window.setTimeout(() => {
      setSearch({ term, status: 'loading', venues: [], error: '' })
      searchVenues(term)
        .then((response) => {
          if (isCurrent) {
            setSearch({ term, status: 'done', venues: response.venues, error: '' })
          }
        })
        .catch((error) => {
          if (isCurrent) {
            setSearch({
              term,
              status: 'error',
              venues: [],
              error: error.message || 'Saved venues could not be searched.',
            })
          }
        })
    }, VENUE_SEARCH_DELAY_MS)

    return () => {
      isCurrent = false
      window.clearTimeout(timeoutId)
    }
  }, [isSearchable, retryCount, searchVenues, term])

  const shownSearch = isSearchable && search.term === term ? search : null

  return (
    <div className="venue-picker">
      <label className="venue-picker__search">
        <span>Search saved venues</span>
        <input
          autoComplete="off"
          placeholder="Venue name or address"
          type="search"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
      </label>

      {shownSearch?.status === 'loading' && (
        <p className="venue-picker__status" role="status">Searching saved venues...</p>
      )}

      {shownSearch?.status === 'error' && (
        <div className="venue-picker__error">
          <FormErrorMessage>{shownSearch.error}</FormErrorMessage>
          <button
            className="venue-picker__button"
            type="button"
            onClick={() => setRetryCount((count) => count + 1)}
          >
            Try again
          </button>
        </div>
      )}

      {shownSearch?.status === 'done' && shownSearch.venues.length === 0 && (
        <p className="venue-picker__status" role="status">No saved venues match.</p>
      )}

      {shownSearch?.status === 'done' && shownSearch.venues.length > 0 && (
        <ul className="venue-picker__results" aria-label="Matching saved venues">
          {shownSearch.venues.map((venue) => (
            <li key={venue.id}>
              <button
                className="venue-picker__result"
                type="button"
                onClick={() => onSelect(venue)}
              >
                <strong>{venue.name}</strong>
                <span>{formatVenueAddress(venue)}</span>
              </button>
            </li>
          ))}
        </ul>
      )}

      <button className="venue-picker__button" type="button" onClick={onCreateNew}>
        Create new venue
      </button>
    </div>
  )
}

export default VenuePicker

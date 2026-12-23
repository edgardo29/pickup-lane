import { useId } from 'react'

// The search box and result list shared by the Roster and Host panels. Each
// result shows why it cannot be chosen when canSelectUser rejects it. The label
// names only the box; the results sit beside it.
function AdminOfficialGameUserSearchField({
  canSelectUser,
  getResultLabel,
  label,
  search,
}) {
  const {
    changeSearchQuery,
    searchQuery,
    searchResults,
    searchState,
    searchStatusMessage,
    selectedUser,
    selectUser,
  } = search
  const inputId = useId()

  return (
    <div className="admin-official-field">
      <label htmlFor={inputId}>{label}</label>
      <div className="admin-official-user-search">
        <input
          id={inputId}
          autoComplete="off"
          placeholder="Search name or email"
          type="search"
          value={searchQuery}
          onChange={(event) => changeSearchQuery(event.target.value)}
        />
        {searchStatusMessage && (
          <div className="admin-official-user-search__results admin-official-user-search__results--status">
            <p
              className={[
                'admin-official-user-search__status',
                searchState === 'error'
                  ? 'admin-official-user-search__status--error'
                  : '',
              ].filter(Boolean).join(' ')}
            >
              {searchStatusMessage}
            </p>
          </div>
        )}
        {searchResults.length > 0 && (
          <div className="admin-official-user-search__results">
            {searchResults.map((user) => (
              <button
                key={user.user_id}
                aria-pressed={selectedUser?.user_id === user.user_id}
                className={selectedUser?.user_id === user.user_id ? 'is-selected' : ''}
                disabled={!canSelectUser(user)}
                type="button"
                onClick={() => selectUser(user)}
              >
                <span>
                  <strong>{user.display_name}</strong>
                  {user.email && <small>{user.email}</small>}
                </span>
                <em>{getResultLabel(user)}</em>
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default AdminOfficialGameUserSearchField

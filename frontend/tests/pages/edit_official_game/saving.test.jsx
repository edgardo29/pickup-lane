import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import {
  fakeApi, GAME, id, renderPage, requestsTo, savedGame, signIn, UPDATE, updatedGame,
} from './editOfficialGameTestKit.jsx'

vi.mock('../../../src/lib/apiClient.js', async (importOriginal) => ({
  ...(await importOriginal()), apiRequest: vi.fn(),
}))
vi.mock('../../../src/hooks/useAuth.js', () => ({ useAuth: vi.fn() }))

beforeEach(() => signIn())

// A saved venue name of 150 characters, the longest a venue can have, which
// leaves no room in the game's 150-character title for the format.
const LONG_NAME = `Union Park ${'North Field Complex '.repeat(7)}`.slice(0, 150)
const SHORTENED_TITLE = `${LONG_NAME.slice(0, 144).trimEnd()} 11v11`

// A game Create Official Game made at that venue: its title is the name
// shortened so the format fits.
function gameAtLongNamedVenue() {
  return savedGame({
    title: SHORTENED_TITLE,
    venue_name_snapshot: LONG_NAME,
    format_label: '11v11',
    total_spots: 22,
  })
}

async function changeOnlyPlayerInstructions(user) {
  renderPage()
  await user.click(await screen.findByRole('button', { name: /^Next/ }))
  await user.type(screen.getByRole('textbox', { name: /^Player instructions/ }), 'Meet at the north gate.')
  await user.click(screen.getByRole('button', { name: /^Next/ }))
  await user.click(screen.getByRole('button', { name: 'Save changes' }))
}

describe('Edit Official Game saving', () => {
  it('F31-4: on a game at a venue with a long name, changing only the player instructions saves them', async () => {
    const game = gameAtLongNamedVenue()
    fakeApi({ [GAME]: { game }, [UPDATE]: ({ body }) => updatedGame(game, body) })
    const user = userEvent.setup()

    await changeOnlyPlayerInstructions(user)

    expect(await screen.findByRole('heading', {
      name: `Official Game Manage /admin/official-games/${id(1)}`,
    })).toBeInTheDocument()
    const saved = requestsTo(UPDATE)
    expect(saved.map(({ path }) => path)).toEqual([`/admin/official-games/${id(1)}`])
    expect(saved[0].body.game_notes).toBe('Meet at the north gate.')
  })

  it('F31, Section 4.1: the title saved for a game at a venue with a long name is the name shortened to fit, followed by the format', async () => {
    const game = gameAtLongNamedVenue()
    fakeApi({ [GAME]: { game }, [UPDATE]: ({ body }) => updatedGame(game, body) })
    const user = userEvent.setup()

    await changeOnlyPlayerInstructions(user)

    await screen.findByRole('heading', { name: /^Official Game Manage/ })
    expect(requestsTo(UPDATE).map(({ body }) => body.title)).toEqual([SHORTENED_TITLE])
  })
})

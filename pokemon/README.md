# Pokémon profile READMEs

Two GitHub profile READMEs for **Anurag Bhowmick** (`the-wilful-youth`). Each one is a Pokémon game
interface, and either can be used on its own. Setup is in [SETUP.md](SETUP.md); the short version is
`pokemon/use.sh <design>`, commit, push, then run the workflow once.

| # | Design | Metaphor | Preview |
|---|---|---|---|
| 01 | [Pokédex](01-pokedex/) | One red Pokédex running down the page, with Game Boy LCD screens, party slots, a badge case and save data | [preview](01-pokedex/preview.png) · [notes](01-pokedex/DESIGN.md) |
| 04 | [Emerald](04-emerald/) | A GBA play session: title screen, professor intro, trainer card, bag, save, map, link cable | [preview](04-emerald/preview.png) · [notes](04-emerald/DESIGN.md) |

## Which one?

| | 01 Pokédex | 04 Emerald |
|---|---|---|
| Feel | One continuous device; compact | A game you play top to bottom; longer |
| Page length (desktop) | ~3,900 px | ~6,000 px |
| Custom assets | 640 KB / 53 SVGs | 580 KB / 26 SVGs |
| Maintenance | Harder: the red side pieces are sized to today's widget cards. If a widget host changes card size, update `WIDGETS` in `assets/build.py` and rebuild | Easier |
| Known quirk | A 1px seam can appear between rows at some widths, mostly in light mode | On phones, the party plates wrap under their sprites |

## Common to both

- **Every mandatory item is present:** name, username, tagline, about, interests, all 34 stack items in
  6 categories, stats, top languages, streak, trophies, activity graph, philosophy, visitor counter,
  5 socials, snake, header and footer. Each design also has a plain-text version in a `<details>` block.
- **Custom SVGs are original UI art,** with solid backgrounds so they read in light and dark mode. Animations
  stop for visitors who turn on reduced motion. Edit text in `assets/build.py` and rebuild.
- **Pokémon sprites are hotlinked** from PokéAPI, never copied into the repo, and credited in each footer.
- **Snake and activity graph are self-hosted** in `.github/workflows/pokemon-snake.yml`, using only `GITHUB_TOKEN`.

## What was verified and what wasn't

- **Verified:**
  - Both designs rendered through GitHub's markdown API and CSS, in light and dark, and reviewed visually.
  - Every external image and link returns 200, with three exceptions:
    - LinkedIn blocks automated checks.
    - The expired Discord invite.
    - The output-branch images, which 404 until the workflow runs.
- **Not verified:**
  - The workflow on GitHub itself, since it hasn't run yet.
  - Real phone widths below about 500 px.
  - Animations while running.
- **To fix by hand:** the Discord invite is expired; see SETUP.md.

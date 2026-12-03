# Setup

Two Pokémon-themed profile READMEs live in this folder. One of them becomes your live profile
when it is copied to the repo root as `README.md`.

## 1. Turn on the image pipeline (once)

Snakes and activity graphs are built by `.github/workflows/pokemon-snake.yml` and pushed to the `output` branch.
Until it has run once, those images show as broken.

1. Push this repo to GitHub.
2. **Settings → Actions → General → Workflow permissions** → select **Read and write permissions** → Save.
   (The workflow also declares `permissions: contents: write`; some accounts still need this switch.)
3. **Actions → "Pokémon snake + activity" → Run workflow.** Takes about a minute.
4. Check that `https://github.com/the-wilful-youth/the-wilful-youth/tree/output/pokemon` lists
   `snake-*-light.svg`, `snake-*-dark.svg` and `activity-*.svg` for both designs.

After that it runs every 6 hours and on every push to `main`. It uses only the built-in
`GITHUB_TOKEN`, so no secret or personal access token is needed. The workflow still builds
`github-snake.svg`, `github-snake-dark.svg` and `ocean.gif`, so your current README keeps working.

## 2. Pick a design

```sh
pokemon/use.sh 04-emerald   # or 01-pokedex
git add README.md && git commit -m "Profile: Emerald" && git push
```

`use.sh` backs up your current `README.md` to `README.backup.md`, copies the design to the root, and
rewrites `assets/...` paths to `pokemon/<design>/assets/...`. To switch designs, run it again.

## 3. Edit your profile (Emerald)

Everything on the title screen, intro dialogue, trainer card, party and bag lives in
**`pokemon/04-emerald/profile.toml`**. Edit it and push; you can do this on github.com too
(open the file → pencil icon → *Commit changes*). The **Rebuild Emerald profile** Action
(`.github/workflows/rebuild-profile.yml`) then redraws the images, syncs the README text and
alt texts, copies the result to your root `README.md`, and commits it, usually within two minutes.

- **A field that's too long, or a character the pixel font can't draw,** makes that run fail with a
  message naming the field, e.g. `[trainer] class: "…" is 33 characters, max is 21`. Your live
  profile stays as it was until you fix it.
- **To change the photo,** replace `pokemon/04-emerald/assets/portrait.jpg` with any picture. It's
  centre-cropped to the frame. Set `photo_style = "photo"` for the plain photo instead of pixel art,
  or `photo = ""` to show the monogram. Phone photos can contain your location: export or
  screenshot the picture first, or crop it like `portrait.jpg` was.
  A file named `photo.jpg` is git-ignored, so you can keep an uncropped original next to it safely.
- **Don't edit the root `README.md` directly;** the Action overwrites it. For layout or link changes,
  edit `pokemon/04-emerald/README.md`; pushing that also triggers the rebuild.
- **Locally:** `python3 pokemon/04-emerald/assets/build.py && pokemon/use.sh 04-emerald`
  (needs `pip install pillow` for the photo).

Other designs: edit `pokemon/<design>/README.md` or `assets/build.py`, then run `use.sh` again.
Activity graph look: `pokemon/_tools/activity.py` (`THEMES`). Snake colours: `pokemon-snake.yml`.

## 4. Preview locally (optional, macOS + Chrome + `gh`)

```sh
GITHUB_TOKEN=$(gh auth token) python3 pokemon/_tools/activity.py pokemon/_preview/output/pokemon
pokemon/_tools/preview.sh pokemon/04-emerald 1000 5000     # light + dark PNGs in pokemon/_preview/
pokemon/_tools/preview.sh pokemon/04-emerald 420 9000      # mobile width
```

## Things to fix by hand

- **Discord:** `https://discord.gg/ajqnqjPf` is expired ("Unknown Invite"). Create a new invite with
  *Expire after: Never*, then replace the URL in the design you use: `grep -rl ajqnqjPf pokemon/`.

## Third-party services

| Used for | Host | If it breaks |
|---|---|---|
| Stats, top languages | github-stats-extended.vercel.app (a maintained github-readme-stats fork) | Self-host [github-readme-stats](https://github.com/anuraghazra/github-readme-stats) on Vercel and swap the host |
| Streak | streak-stats.demolab.com | Self-host [github-readme-streak-stats](https://github.com/DenverCoder1/github-readme-streak-stats) |
| Trophies | github-profile-trophy-kappa.vercel.app (a public deploy of github-profile-trophy) | Self-host [github-profile-trophy](https://github.com/ryo-ma/github-profile-trophy) |
| Yearly contribution card | github-profile-summary-cards.vercel.app | Remove; the self-hosted activity graph covers this |
| Visitor counter | komarev.com | — |
| Icons, badges | skillicons.dev, img.shields.io | — |
| Pokémon sprites | PokéAPI sprites repo | Hotlinked, never copied into this repo |
| Snake | Platane/snk (GitHub Action) | — |
| Activity graph | `pokemon/_tools/activity.py` (yours, in the workflow) | — |

The original public instances of github-readme-stats (503), github-profile-trophy (402) and
github-readme-activity-graph (402) were down when this was built, which is why the hosts above differ
from the usual ones. Free hosted widgets come and go, so check them now and then.

## Pokémon artwork

Pokémon and all sprites © Nintendo / Creatures / GAME FREAK / The Pokémon Company. These designs are
fan-made and non-commercial. Sprites are hotlinked from PokéAPI and never stored here.
Every custom SVG in `assets/` is original UI art: frames, screens, badges and maps. None of them redraw
Pokémon characters or the Pokémon logo.

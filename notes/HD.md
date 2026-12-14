# Har-Bur Archeology HD — design notes

Forked from har-bur-archaeologist commit 7961525. The original repo is unchanged.

## Economy
- Earn rates: $1 per soil/sand block, $5 per stone/rock/mud-brick block (paid in `breakTile` through `HD.pay`).
- Measured per site: ~25,000 soil + ~1,800 rock + ~690 brick ≈ $37,500 of earth.
- Prices (`PRICES` in src/hd.js):
  - hats $30 each
  - Master Brush $900
  - Epic $1,500
  - Jeep $3,000
  - Legendary $4,500
  - Mythic $9,000
  - Dynamite $14,000
- Everything together ≈ $33k (about 88% of a site). Epic + Legendary + Mythic = $15k, about 40% of a site, which is a real grind: a normal full clear of a site digs only part of its earth.
- Dynamite is the most expensive item and a one-time buy (3 sticks). Blasts pay $0 so players can't use them to farm cash.

## Why cash and gear reset per site
The brief says unlocks vanish on the next level and must be rebought. Cash resets too. Otherwise players could bank money at one site and buy everything instantly at the next, which would undo the grind. Each site is its own economy. State lives in `st.shop` inside that site's level state, so it's saved with that site and restored when you return.

## Mechanics
- Multi-shovels dig a strip perpendicular to the dig direction (2 = target + the tile above/the facing side, 3 = ±1, 5 = ±2). Only soil/brick tiles in the strip are dug (rock still needs the pick). Any artifact in the strip triggers the shovel mishap (crack + re-bury).
- Dynamite: radius 25 tiles, 3 s fuse. It doesn't touch bedrock, the site borders or the camp pad. Artifacts in the blast are re-buried with `randomSpot`, kept outside the crater and away from the player (mishap, −150).
- Jeep: drive mode on the natural surface with 1-tile step-ups. Hover/rocket mode triggers only when both wheels are over a dug hole. Thrust lifts it to the rim. It lands when both wheels sit on natural-height ground for 0.2 s. Wheels squash to horizontal discs (DeLorean style) with rocket flames, smoke and sound.
- Hats: per-site set of 3 (`HATS`, `HATFIT`), drawn on the head anchor from SPRMETA (headX, headW) in all poses, including in the jeep.
- Walk cycle: frames 12–15 were appended to every hero strip by `tools/process_hd.py walk`.
- Hints: `Dig.tip()` shows each tip once ever (localStorage `harburhd_tips` plus profile).
- Cheats: `indianajones` and `sand` set `st.cheated`, and `initials()` then skips the Hall of Fame. While a cheat word is being typed, the letter hotkeys (N mute, B, T, F, M…) are suppressed.

## Storage
All keys are prefixed `harburhd_` because the game shares the github.io origin with the original. The audio preference is still shared.

## Tests
- `python3 tests/test_game.py` — original suite adapted (104 checks).
- `python3 tests/test_hd.py` — HD features (49 checks). It also writes 1920×1080 shots to shots/hd_*.png.
- `python3 tests/hat_sheet.py` — contact sheet of all 15 hats on different heroes.

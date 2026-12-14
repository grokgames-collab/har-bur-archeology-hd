# ⛏️ Har-Bur Archeology HD

**Har-Bur Archeology HD** is the store-and-gear edition of Har-Bur Archaeologist: an anime-styled archaeology adventure for upper-middle-school players, inspired by DiG-iT! Games' *Excavate!* ("Dig It!") series. Dig up **150 real artifacts** from ancient **Mesopotamia, Egypt, India, China and Greece**, read about each one, answer the curator's question, and build five museums.

**▶ Play:** https://grokgames-collab.github.io/har-bur-archeology-hd/
**⬇ Single-file download:** [`har-bur-archeology-hd.html`](har-bur-archeology-hd.html). It is one self-contained HTML file with all art, fonts, music and sound inside, so it works offline.

## Features
- Title screen, then a level list (Mesopotamia → Egypt → India → China → Greece). Only Mesopotamia starts unlocked; the other sites unlock with codes typed on that screen.
- Hand-painted anime look: every archaeologist is an animated sprite (idle, walk, pick, shovel, trowel, brush, climb, celebrate) with rim light and hair sway. Tools, terrain strata, camp props and lamps are painted, and digs throw chips, sparks and dust.
- No map, radar or detector. The only clues are faint flecks in the soil right next to a find (which look just like the natural debris everywhere) and an occasional hollow sound when you strike next to one.
- 10 playable archaeologists, each with a backstory and a field talent.
- Each site is a huge excavation, 360 × 96 tiles, with strata, rock, buried mud-brick ruins and caverns. Thirty artifacts are hidden in it, and finding all of them should take about an hour or more.
- **Gentle technique:** look for flecks of pottery, charcoal and bone in freshly exposed soil. When you step or aim within a few blocks of a buried find, a soft chime and an amber "Artifact nearby" warning appear — they do not point the way, they only tell you something is close, so you can switch to the **Trowel** to expose it and the **Brush** to lift it out. A shovel blow on an artifact, or a pickaxe swing right beside one, cracks it loose and it gets re-buried somewhere else.
- Museums: each find goes to the Curator's Desk for a question. A wrong answer re-buries the artifact at random. A right answer puts it in an interactive exhibit you can turn, zoom and read.
- Scoring rewards fast finds, right answers, total time and accuracy. Three save slots, autosave, a victory deed cutscene, initials and a Hall of Fame.
- Earn all five deeds to get the **Golden Key** cutscene and the Hall of All Museums, which includes an atlas of the real museums that hold each artifact.
- **Replays:** once you earn a museum's deed, a **See deed!** button appears in that museum to rewatch the cutscene. In the Greece museum a **Golden Key** button replays the key cutscene once you have the key. Replays never change your score, saves or the Hall of Fame, and skip the initials step.
- **Curator mode (preview cheat):** type `museum` on any screen (not inside a text box) to unlock all five sites and show all 150 artifacts, every deed and the Golden Key. Nothing is written to save slots or high scores. Type `museum` again to put everything back exactly as it was. While it is on, "Visit site" opens the sites with every artifact already on display.
- Camp props (tent, sign, crates, barrels, lamppost, sieve, wheelbarrow, tripod) are planted into the ground, with grass/dirt drawn over their bases, so nothing floats.

## New in HD
- **Trading post at every basecamp.** Each civilization has its own painted stall (walk up to it and press **B**, or click 🛒 Store in the HUD). The cash counter sits next to your portrait.
- **Earn cash by digging:** **$1** for every soil/sand block you remove, **$5** for every block of stone, rock or mud-brick. Dynamite blasts pay nothing, so you can't farm with them.
- **Store prices** (they climb steeply, so you have to grind):

| Item | Price | What it does |
|---|---|---|
| Hats ×3 (different set at each site) | $30 each | Cosmetic only. Shows in every pose and in the jeep. |
| Master Brush | $900 | Brushes twice as fast. |
| Epic Shovel | $1,500 | Digs 2 blocks at a time. |
| Site Jeep (different look at each site) | $3,000 | Open-top jeep for driving the surface. When it falls into a dig hole, the wheels fold flat and rockets lift it out. |
| Legendary Shovel | $4,500 | Digs 3 blocks at a time. |
| Mythic Shovel | $9,000 | Digs 5 blocks at a time. |
| Dynamite (one-time buy) | $14,000 | 3 sticks. Each blast clears a 25-block radius in every direction. |

  One site holds about $37,500 of diggable earth, so buying everything takes nearly a full site of digging.
- **Gear stays at its site.** On the next site your wallet and gear start at zero and you have to rebuy. Everything you bought at a site is kept in that site's save, so coming back restores it.
- **Multi-block shovels:** the 2/3/5-wide shovels dig a strip across the direction you're digging (the strip is outlined while you aim). The gentle-technique rule still applies: if any block in the strip holds an artifact, it cracks and is re-buried somewhere else.
- **Dynamite:** press **T** to light a stick, then run. The 3-second fuse ends in a fireball, a shockwave, smoke, flying debris, a screen flash and shake. Bedrock, the site edges and the camp ground survive. Artifacts caught in the blast crack and are re-hidden outside the crater (−150 each).
- **Jeep:** press **F** next to it to get in or out (you can only get out once it has landed). Drive with **A/D**. Your archaeologist sits visibly in the open cab, the wheels spin and the suspension bounces. If it drops into a dig hole, the wheels fold horizontal and rockets fire to lift it back to the surface (hold **W/Space** for extra thrust). On landing the wheels fold back down. The jeep can't dig.
- **Walk cycle:** all 10 archaeologists now have a real 4-frame stepping-leg animation.
- **Quieter hints:** each dig tip appears only once, ever. The "Artifact nearby" banner shortens after its first few appearances, and the controls line hides after your first 90 seconds.
- **Shovel switching:** **↑/↓** arrows or the mouse wheel (while holding the shovel) cycle through the shovels you own. The HUD slot shows which one is selected. Climbing trench walls now uses **W/S** only.

## Cheat codes (type anywhere outside a text box)
- `museum` — curator preview (unchanged from the original game).
- `indianajones` — unlocks every store item for the current site, including all hats, the jeep and the 3 sticks of dynamite.
- `sand` — removes all the earth (bedrock and the camp ground stay) and exposes every buried artifact. Just walk up to an artifact to pick it up and answer its question.
- A dig where you used a cheat is never added to the Hall of Fame.

HD keeps its own save slots and scores (`harburhd_` keys), so it never mixes with the original game's progress.

Built for a desktop Windows browser with keyboard and mouse (it opens straight from file://).

Controls: A/D move · Space jump · W/S climb trench walls · hold mouse to dig · 1–4 tools · ↑/↓ or wheel switch shovels · L lamp · B store · T dynamite · F jeep · M museum · Esc pause · N mute.

Artifact illustrations are artistic renderings of the real objects. Source modules are in `src/`, and `tools/build.py` builds the single file.

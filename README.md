# Ocarina of Time + Banjo-Tooie in one program

A fan project, still in the making. You need your own copies of both games: there are no ROMs
or game assets in here. Who made what it is built on, the licenses and our changes are in
[CREDITS.md](CREDITS.md).

One Windows program that runs both games in one window, as one game with one save
and one slot in Archipelago (`apworld/`: the game "Ocarina and Banjo-Tooie"). The
title screen, which Ocarina shows for both games (`CrossoverTitle.cpp`), asks for the server and the
slot; the seed's settings say which game to
start in and what finishes the seed. Continuing goes on in the game played last.

The doors: Banjo's house and yard, on the grassy cliff at Hyrule Field's west side, leads to Banjo-Tooie.
Saria's house, where Banjo's stood in Spiral Mountain, leads back: the two traded places. The
game you don't start in is closed until its item is found: Banjo's door is locked
without Banjo's House Key, and Mido stands in Saria's doorway until he is brought
Saria's Note. The game you leave is paused where you left it. The first visit to a
game starts at its normal start, until its character has been to their own door.

The win: `apworld/oot_tooie/win.py` has the options for what opens the rainbow bridge,
Ganon's boss key and Hag 1, and for what wins the seed. The seed gives each game what
is needed as text (`medallion:6,jiggy:40`), and both count the items the server sent
(`client/crossover_needs.cpp`). Hag 1 is a location of its own, whose item is always the
"Victory over Hag 1". Ganon's door stays sealed until then if both are to be beaten.
`crossover_health_link` is an option too: health goes through the doors as a share of
the most each can have (`client/crossover_health.cpp`).

L on either game's pause screen opens the status page, one side for each world, with what
the player has in both (`client/crossover_page.cpp`; `soh/soh/CrossoverPage.cpp` and
`src/crossover_status.cpp` show it). What a seed doesn't shuffle is left out of Hyrule's
side. The icons are not in here: Ocarina writes them to `status-page.bin` at start-up,
its own from the player's files and Tooie's from the PopTracker pack for Banjo-Tooie if
the player has it (in `packs` beside the program, or where PopTracker keeps its packs),
or else painted from Tooie's models.

Both houses are made at start-up from the player's own files. Tooie reads Saria's
house and Mido from `oot.o2r` (`src/crossover_ocarina_models.cpp`,
`src/crossover_saria_house.cpp` in its patch) and writes Spiral Mountain's model to
`banjos-house.bin`, which Ocarina reads (`soh/soh/CrossoverHouse.cpp`). Enemies that
come near Banjo's house are moved aside, not removed. In Kokiri Forest, Saria's house
is gone (`soh/soh/CrossoverForest.cpp`): its hearts and whoever was inside are where it
stood, the bridge is reached over a bank, and `CrossoverForest_BringHouseBack(true)`
puts the house back.

An item found in the other game sounds as it does in its own. At start-up Tooie plays
its jingles from the ROM into `banjos-sounds.bin` (`src/crossover_sounds.cpp`) and
Ocarina its fanfares into `links-sounds.bin` (`soh/soh/CrossoverSounds.cpp`); which item
has which sound is in `include/crossover_sounds.h`.

Banjo teaches Link his song in the yard: "HF Song from Banjo" is a location and "Banjo's
Song" an item that warps Link there. The lesson waits until Link has an ocarina and, in a
seed that shuffles them, the buttons for its notes; the seed's logic asks for the same.
Tooie writes Banjo to `banjo-2.bin` (`src/crossover_banjo.cpp`), Ocarina has the lesson
(`soh/soh/CrossoverBanjo.cpp`, with his lines), and `music/banjos-song.mp3` is the music.

The first time that Link comes to Hyrule Field as a child, the house crashes down there out of a
hole in the sky (`soh/soh/CrossoverCrash.cpp`; START skips it). Not in a seed that starts with
Banjo, and not when Link comes out at the house itself.

What the people of each game say about the other world is in `include/crossover_lines.inc`,
written by Gemini and used word for word. Who says what and when: `soh/soh/CrossoverTalk.cpp`
for Ocarina, `src/crossover_talk.cpp` for Tooie, where `src/crossover_faces.cpp` paints
Mido and Saria for the talk boxes from the Ocarina files. What Banjo has heard is kept
beside his save.

Visitors: `include/crossover_people.h` lists the characters who stand in the other game once the
doors are open, and the places the seed picks from. Ocarina draws Tooie's from `people-1.bin`
(`CrossoverPeople.cpp`), which Tooie writes from its ROM; Tooie draws Ocarina's from `oot.o2r`
(`src/crossover_people.cpp`). Their lines are in `include/crossover_people_lines.inc`.

- `host/`: the program. Loads each game as a DLL and gives it a child window.
  `shared_save.cpp` is the shared save, `crossover-save.ini`. Tooie only starts once the title
  screen is over.
- `apworld/`: `build.py` makes the combined apworld out of the two games' own.
  Ocarina's rules (what Link needs to get where) are Ship's own: `tools/ship_logic.py`
  turns the C++ into `apworld/oot_tooie/ship/table.py`, `helpers.py` and `names.py`. Run it
  again when Ship's rules change; don't edit those three. What it can't turn over is
  written by hand in `ship/__init__.py`.
- `client/`, `include/`: the small interface compiled into each game.
- `patches/`: our changes to each game, applied to the commits in `sources.env`.
- `test/run_wine.sh`: tests the host under Wine with two stand-in games.

F7 switches games by hand. `crossover.log` records switches and Tooie map changes.
No ROMs or game assets are included; both games ask for your own on first run.

A new game moves both games' files to `Old saves/`; nothing is deleted.

## Open
- SDL may not see keyboard focus for Tooie's window, because it is a child window.
- Tooie's own fullscreen option does not work inside the shared window.
- The build machine has no graphics card, and Tooie's renderer crashes there; the
  unmodified port does the same.

## Builds
Builds are started by hand (`build.yml`), never by a push. `build.yml` builds each game only if its patch, `client/`, `include/`, `fetch.sh` or `sources.env`
changed, and otherwise uses the last build of it (over an hour without caches). `smoke.yml`, started by
hand, rebuilds only the host and joins it to an earlier build's games. `CROSSOVER_SOLO=0` or `1` starts only Ocarina or only Tooie. `CROSSOVER_START=new`
or `continue` goes on without the title screen.

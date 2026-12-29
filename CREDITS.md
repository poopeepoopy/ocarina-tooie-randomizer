# Credits, licenses and our changes

This is a fan project. It isn't affiliated with or endorsed by Nintendo, Rare, Microsoft, or
any of the projects below. Please don't report its problems to them.

There is no ROM in here, and none of either game's pictures, models, sounds or music. The
program reads those from the player's own copies when it starts.

## What it is made from

| Project | Used for | License |
|---|---|---|
| [Ship of Harkinian](https://github.com/HarbourMasters/Shipwright) by the Harbour Masters, in the [Archipelago version](https://github.com/jeromkiller/Shipwright_archipellago) by jeromkiller | Ocarina of Time | We found no license for its source code. Its own art is under CC BY-NC 4.0 with extra permission for Ship projects; its makers are listed in its `CREDITS.md`, which comes with every build as `Ship-credits.md` |
| [libultraship](https://github.com/Kenix3/libultraship) | Ship's engine | MIT |
| [OoT-Randomizer](https://github.com/TestRunnerSRL/OoT-Randomizer) | Ship's randomizer logic is derived from it, and so is `apworld/oot_tooie/ship` | MIT, see below |
| [Banjo-Tooie: Recompiled](https://github.com/Vidanox/BanjoTooieRecompiled) by Vidanox, in the [Archipelago version](https://github.com/jacki3chun/BanjoTooieRecompiled) by jacki3chun | Banjo-Tooie | GPL-3.0; its README lists what it is built on (N64Recomp, N64ModernRuntime, RT64, RecompFrontend, fonts) |
| [Archipelago-BanjoTooie](https://github.com/jjjj12212/Archipelago-BanjoTooie) by g0goTBC, Austin and jjjj12212, in the [version](https://github.com/jacki3chun/Archipelago-BanjoTooie) by jacki3chun | Tooie's randomizer world | MIT |
| [AP-Banjo-Tooie](https://github.com/Auztin/AP-Banjo-Tooie) by Austin | Addresses in Tooie's memory | MIT |
| [Archipelago](https://github.com/ArchipelagoMW/Archipelago) | The multiworld randomizer both worlds are for | MIT |

`fetch.sh` downloads the two games' projects at the commits in `sources.env`. They are not
copied into this repository, apart from the lines around our changes in `patches/`.

## Our changes

Every change to the two games is in `patches/`, made in December 2026: `oot.patch` and
`oot-libultraship.patch` for Ship of Harkinian, `tooie.patch` for Banjo-Tooie: Recompiled,
`apworld-tooie.patch` for its randomizer world. New files there begin with `Crossover` or
`crossover_`. In short: both games run in one program with one save and one randomizer slot,
doors lead from one to the other, and items, characters, scenes and the final boss cross over.

## License of our own part

`patches/tooie.patch`, `host/`, `client/`, `include/`, `apworld/` (apart from what is derived
from the projects above), `tools/` and `test/` are under the GNU General Public License,
version 3; see `COPYING`. Our lines in the patches for Ship of Harkinian may be used under it
too. This gives no rights to the code of the projects themselves.

`music/banjos-song.mp3` is our own track. It may be shared as part of this project; for any
other use, please ask.

Most of the code is written with Claude, an AI model by Anthropic, and most of the new
dialogue with Google's Gemini.

## MIT notice for the parts derived from OoT-Randomizer

MIT License

Copyright (c) 2017 Amazing Ampharos

Credit for contributions to Junglechief87 on this and to LLCoolDave and
KevinCathcart for their work on the Zelda Lttp Entrance Randomizer which
was the code base for this project.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## MIT notice for the Tooie randomizer world (`patches/apworld-tooie.patch`)

MIT License

Copyright (c) 2026 g0goTBC, Austin, and jjjj12212

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

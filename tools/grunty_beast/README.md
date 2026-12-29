The big Gruntilda who takes Ganon's place, modelled for this project. `export.py` makes
`client/grunty_beast.inc`. It reads Ganon's skeleton and one pose from the player's own
`oot.o2r`, to know where the limbs are; nothing from the game goes into the result.

    pip install numpy scikit-image fast-simplification pillow
    unzip oot.o2r -d /tmp/o2r
    OOT_O2R=/tmp/o2r python3 export.py ../../client/grunty_beast.inc

`python3 beast.py` draws a preview, `beast.png`, without the game.

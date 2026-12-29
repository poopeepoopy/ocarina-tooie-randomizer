"""Ocarina's entrance shuffles. The names and what they do are Ship of Harkinian's."""
from Options import Choice, Toggle


class ShuffleDungeonEntrances(Choice):
    """Shuffles the entrances of the dungeons, the Bottom of the Well, the Ice Cavern and the Gerudo Training Ground.
    Opens the Deku Tree, the Fire Temple and the Bottom of the Well for both ages.
    On Plus Ganons: Ganon's Castle too."""
    display_name = "Shuffle Dungeon Entrances"
    option_off = 0
    option_on = 1
    option_on_plus_ganons = 2
    default = 0


class ShuffleBossEntrances(Choice):
    """Shuffles which boss is behind which boss door.
    Age Restricted: a child's boss stays in a child's dungeon, and an adult's in an adult's.
    Full: any boss can be anywhere."""
    display_name = "Shuffle Boss Entrances"
    option_off = 0
    option_age_restricted = 1
    option_full = 2
    default = 0


class ShuffleGanonsTowerEntrance(Toggle):
    """Ganon's Tower counts as a boss room when boss entrances are shuffled."""
    display_name = "Shuffle Ganon's Tower Entrance"


class ShuffleOverworldEntrances(Toggle):
    """Shuffles the ways between the areas outside."""
    display_name = "Shuffle Overworld Entrances"


class ShuffleInteriorEntrances(Choice):
    """Shuffles the doors of houses, shops and Great Fairy Fountains.
    All: also Link's house, the Temple of Time, the windmill and the Kakariko potion shop."""
    display_name = "Shuffle Interior Entrances"
    option_off = 0
    option_simple = 1
    option_all = 2
    default = 0


class ShuffleThievesHideoutEntrances(Toggle):
    """Shuffles the ways between the Gerudo Fortress and the Thieves' Hideout."""
    display_name = "Shuffle Thieves' Hideout Entrances"


class ShuffleGrottoEntrances(Toggle):
    """Shuffles the grottos and graves."""
    display_name = "Shuffle Grotto Entrances"


class ShuffleOwlDrops(Toggle):
    """Shuffles where Kaepora Gaebora sets Link down."""
    display_name = "Shuffle Owl Drops"


class ShuffleWarpSongs(Toggle):
    """Shuffles where the six warp songs lead. Banjo's Song always leads to Banjo's house."""
    display_name = "Shuffle Warp Song Destinations"


class ShuffleOverworldSpawns(Toggle):
    """Shuffles where Link starts after loading the game, as a child and as an adult."""
    display_name = "Shuffle Overworld Spawns"


class DecoupledEntrances(Toggle):
    """Going back through an entrance doesn't lead to where you came from."""
    display_name = "Decouple Entrances"


class MixDungeonEntrances(Toggle):
    """Shuffled dungeon entrances join the mixed pool. It takes two kinds to mix."""
    display_name = "Mix Dungeon Entrances"


class MixBossEntrances(Toggle):
    """Shuffled boss entrances join the mixed pool, if they are shuffled in full."""
    display_name = "Mix Boss Entrances"


class MixOverworldEntrances(Toggle):
    """Shuffled overworld entrances join the mixed pool."""
    display_name = "Mix Overworld Entrances"


class MixInteriorEntrances(Toggle):
    """Shuffled interior entrances join the mixed pool."""
    display_name = "Mix Interior Entrances"


class MixThievesHideoutEntrances(Toggle):
    """Shuffled Thieves' Hideout entrances join the mixed pool."""
    display_name = "Mix Thieves' Hideout Entrances"


class MixGrottoEntrances(Toggle):
    """Shuffled grotto entrances join the mixed pool."""
    display_name = "Mix Grotto Entrances"


ENTRANCE_OPTIONS = {
    "shuffle_dungeon_entrances": ShuffleDungeonEntrances, "shuffle_boss_entrances": ShuffleBossEntrances,
    "shuffle_ganons_tower_entrance": ShuffleGanonsTowerEntrance, "shuffle_overworld_entrances": ShuffleOverworldEntrances,
    "shuffle_interior_entrances": ShuffleInteriorEntrances, "shuffle_thieves_hideout_entrances": ShuffleThievesHideoutEntrances,
    "shuffle_grotto_entrances": ShuffleGrottoEntrances, "shuffle_owl_drops": ShuffleOwlDrops,
    "shuffle_warp_songs": ShuffleWarpSongs, "shuffle_overworld_spawns": ShuffleOverworldSpawns,
    "decoupled_entrances": DecoupledEntrances, "mix_dungeon_entrances": MixDungeonEntrances,
    "mix_boss_entrances": MixBossEntrances, "mix_overworld_entrances": MixOverworldEntrances,
    "mix_interior_entrances": MixInteriorEntrances, "mix_thieves_hideout_entrances": MixThievesHideoutEntrances,
    "mix_grotto_entrances": MixGrottoEntrances,
}

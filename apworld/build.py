#!/usr/bin/env python3
"""Builds oot_tooie.apworld: Ocarina and Banjo-Tooie as one Archipelago game.

    python3 apworld/build.py OOT_SOH_DIR BANJO_TOOIE_RECOMP_DIR OUT_DIR

The two games' own worlds (HarbourMasters' oot_soh, and banjo_tooie_recomp with
patches/apworld-tooie.patch) are copied inside this one with the changes below,
so they can be updated without touching oot_tooie/__init__.py. Every change must
still find its text: a world that has moved on stops the build here.
"""
import json
import pathlib
import re
import shutil
import sys
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
GAME = json.loads((HERE / "oot_tooie/archipelago.json").read_text())["game"]

SKIP = shutil.ignore_patterns("test", "docs", "client", "__pycache__", "*.pyc", "Client.py", "BTClient.py",
                              "archipelago.json", "requirements.txt")


def change(path: pathlib.Path, pairs, regex=False):
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        found = len(re.findall(old, text, re.S)) if regex else text.count(old)
        if not found:
            sys.exit(f"{path}: this text is no longer there: {old}")
        text = re.sub(old, lambda _: new, text, flags=re.S) if regex else text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def rename_game(folder: pathlib.Path, old: str):
    for path in folder.rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        text = text.replace(f'"{old}"', json.dumps(GAME))
        # Its own names, so that the separate worlds can stay installed.
        text = re.sub(r"\b_soh_", "_crossover_soh_", text)
        text = re.sub(r"\bsoh_(piece_of_heart_count|heart_count)\b", r"crossover_soh_\1", text)
        path.write_text(text, encoding="utf-8")


# The shuffles that Ship has and oot_soh doesn't: option, class, name, what it does.
SHUFFLES = [
    ("shuffle_bean_souls", "ShuffleBeanSouls", "Shuffle Bean Souls",
     "Shuffles 10 bean souls, one for each place to plant a magic bean. A plant will not appear until you find its soul."),
    ("shuffle_bushes", "ShuffleBushes", "Shuffle Bushes", "Shuffles the 64 bushes of Hyrule Field and Zora's Fountain."),
    ("shuffle_climb", "ShuffleClimb", "Shuffle Climb",
     "Link can't climb ladders, vines and walls until you find Link's Climb."),
    ("shuffle_crawl", "ShuffleCrawl", "Shuffle Crawl", "Link can't crawl into small holes until you find Crawl."),
    ("shuffle_grab", "ShuffleGrab", "Shuffle Grab",
     "Link can't lift, push or pull anything until you find the first of four Strength Upgrades."),
    ("shuffle_speak", "ShuffleSpeak", "Shuffle Speak",
     "Link can't talk to Dekus, Gerudos, Gorons, Hylians, Kokiri and Zoras until you find their Jabber Nut."),
    ("shuffle_open_chest", "ShuffleOpenChest", "Shuffle Open Chests", "Link can't open chests until you find Open Chests."),
]
BEANS = ["Death Mountain Crater", "Death Mountain Trail", "Desert Colossus", "Gerudo Valley", "Graveyard",
         "Kokiri Forest", "Lake Hylia", "Lost Woods Bridge", "Lost Woods", "Zora's River"]
RACES = ["Deku", "Gerudo", "Goron", "Hylian", "Kokiri", "Zora"]
# Their items, with the names that Ship has for them; "Climb" is Banjo-Tooie's.
NEW_ITEMS = {"shuffle_bean_souls": [f"{place} Bean Soul" for place in BEANS], "shuffle_climb": ["Link's Climb"],
             "shuffle_crawl": ["Crawl"], "shuffle_speak": [f"{race} Jabber Nut" for race in RACES],
             "shuffle_open_chest": ["Open Chests"]}
FIRST_ITEM, FIRST_BUSH = 277, 2457


def constant(name):
    return name.replace("'", "").replace(" ", "_").upper()


def add_shuffles(world: pathlib.Path):
    """Ship's own logic instead of the one in oot_soh, and the shuffles that come with it."""
    ship, entrances, small = {}, {}, {}
    exec((world / "entrance_options.py").read_text(encoding="utf-8").replace("from Options import Choice, Toggle",
                                                                             "Choice = Toggle = object"), entrances)
    entrances = {option: kind.__name__ for option, kind in entrances["ENTRANCE_OPTIONS"].items()}
    exec((world / "small_options.py").read_text(encoding="utf-8").replace("from Options import DefaultOnToggle, Range, Toggle",
                                                                          "DefaultOnToggle = Range = Toggle = object"), small)
    small = {option: kind.__name__ for option, kind in small["SMALL_OPTIONS"].items()}
    options = [*(option for option, *_ in SHUFFLES), *entrances, *small]
    exec((world / "ship/names.py").read_text(encoding="utf-8"), ship)
    ocarina = world / "ocarina"
    shutil.rmtree(ocarina / "location_access")
    enums = (ocarina / "Enums.py").read_text(encoding="utf-8")
    old_tricks = re.search(r"class Tricks\(StrEnum\):.*?(?=\nclass |\Z)", enums, re.S)[0]
    regions = "".join(f"    {key} = {json.dumps(name)}\n" for key, name in ship["REGIONS"].items())
    items = [item for names in NEW_ITEMS.values() for item in names]
    bushes = ship["BUSHES"]
    change(ocarina / "Enums.py", [
        (r"class Regions\(StrEnum\):.*?(?=\n\n\n|\Z)", "class Regions(StrEnum):\n" + regions.rstrip()
         + f"\n    KAK_POTION_SHOP_FRONT = {json.dumps(ship['REGIONS']['KAK_POTION_SHOP'])}"),
        (re.escape(old_tricks.rstrip()), old_tricks.rstrip() + "".join(
            f"\n    {key[3:]} = {json.dumps(name)}" for key, name in ship["TRICKS"].items())),
        (r"\n    RESERVATION = ", "".join(f"\n    {constant(item)} = {json.dumps(item)}" for item in items) + "\n    RESERVATION = "),
        # The game finds a check by its name, and these four had one that Ship doesn't know.
        ('"Deku Tree MQ Lobby Grass 6"', '"Deku Tree MQ 2F Grass 1"'), ('"Deku Tree MQ Lobby Grass 7"', '"Deku Tree MQ 2F Grass 2"'),
        ('"HC NL Tree 1"', '"HC NL Tree Near Guards 1"'), ('"HC NL Tree 2"', '"HC NL Tree Near Guards 2"'),
        (r"class Locations\(StrEnum\):\n", "class Locations(StrEnum):\n" + "".join(
            f"    {constant(bush)} = {json.dumps(bush)}\n" for bush in bushes)),
    ], regex=True)
    change(ocarina / "Items.py", [
        ("    Items.RESERVATION: SohItemData(None),\n", "".join(
            f"    Items.{constant(item)}: SohItemData({FIRST_ITEM + i}, IC.progression, 0),\n" for i, item in enumerate(items))
         + "    Items.RESERVATION: SohItemData(None),\n")])
    change(ocarina / "Locations.py", [
        ("\nlocation_data_table: dict[str, SohLocData] = {\n", "\nbushes_location_table: dict[str, SohLocData] = {\n" + "".join(
            f"    Locations.{constant(bush)}: SohLocData({FIRST_BUSH + i}, "
            f"LocTag.{'Hyrule_Field' if bush.startswith('HF') else 'Zoras_Fountain'}),\n" for i, bush in enumerate(bushes))
         + "}\n\nlocation_data_table: dict[str, SohLocData] = {\n    **bushes_location_table,\n")])
    change(ocarina / "Regions.py", [
        (r"from \.location_access(?:\.\w+)? import (?:\w+|\\\n\s+(?:\w+,?\s*(?:\\\n)?\s*)+)\n(?=from|\n)", ""),
        (r"        world\.included_locations\.update\(fish_pond_location_table\)\n",
         "        ages = (\"Child\", \"Adult\") if world.options.pond_fish_age_split else (\"Child\",)\n"
         "        wanted = {f\"LH {age} Pond Fish {i + 1}\" for age in ages for i in range(world.options.pond_fish_count.value)}\n"
         "        world.included_locations.update(\n"
         "            {name: data for name, data in fish_pond_location_table.items() if str(name) in wanted})\n"),
        (r"    tree_location_table, \\\n", "    tree_location_table, \\\n    bushes_location_table, \\\n"),
        (r"    # Set region rules and location rules after.*?set_region_rules\(world\)\n",
         "    if world.options.shuffle_bushes:\n        world.included_locations.update(bushes_location_table)\n\n"
         "    from ..ship import set_region_rules\n    set_region_rules(world)\n"),
    ], regex=True)
    pool = "".join(f"    if world.options.{option}:\n" + "".join(
        f"        items_to_create[Items.{constant(item)}] = 1\n" for item in names) for option, names in NEW_ITEMS.items())
    change(ocarina / "ItemPool.py", [
        ("    # Boss Souls\n    if", pool + "    if world.options.shuffle_grab:\n"
         "        items_to_create[Items.STRENGTH_UPGRADE] += 1\n\n    # Boss Souls\n    if"),
        ("            # TODO Bean Souls\n", "".join(
            f"            if world.options.{option}:\n" + "".join(
                f"                items_to_create[Items.{constant(item)}] += 1\n" for item in names)
            for option, names in NEW_ITEMS.items())),
    ])
    change(ocarina / "Options.py", [
        ("\nclass ShuffleFountainFairies(Toggle):\n", "".join(
            f'\nclass {name}(Toggle):\n    """\n    {text}\n    """\n    display_name = "{label}"\n\n'
            for _, name, label, text in SHUFFLES) + "\nclass ShuffleFountainFairies(Toggle):\n"),
        ("    shuffle_boss_souls: ShuffleBossSouls\n", "    shuffle_boss_souls: ShuffleBossSouls\n" + "".join(
            f"    {option}: {name}\n" for option, name, *_ in [*SHUFFLES, *entrances.items(), *small.items()])),
        ("        ShuffleBossSouls,\n", "        ShuffleBossSouls,\n" + "".join(f"        {name},\n" for _, name, *_ in SHUFFLES)),
        ("soh_option_groups = [\n", "soh_option_groups = [\n    OptionGroup(\"Ocarina Entrances\", [\n" + "".join(
            f"        {name},\n" for name in entrances.values()) + "    ]),\n    OptionGroup(\"More Ocarina Options\", [\n" + "".join(
            f"        {name},\n" for name in small.values()) + "    ]),\n"),
        ("from .Enums import Tricks,", f"from ..entrance_options import {', '.join(entrances.values())}\n"
         f"from ..small_options import {', '.join(small.values())}\nfrom .Enums import Tricks,"),
    ])
    change(ocarina / "__init__.py", [
        ("from .location_access.overworld.castle_grounds import LocalEvents\n", ""),
        ('            "shuffle_boss_souls": self.options.shuffle_boss_souls.value,\n',
         "".join(f'            "{option}": self.options.{option}.value,\n' for option in ["shuffle_boss_souls", *options])
         + '            "entrances": self.entrance_shuffle.overrides if self.entrance_shuffle else [],\n')])
    line = '            world.options.shuffle_boss_souls.value = world.passthrough["shuffle_boss_souls"]\n'
    change(ocarina / "UniversalTracker.py", [(line, line + "".join(
        f'            world.options.{option}.value = world.passthrough.get("{option}", world.options.{option}.default)\n' for option in options))])


def main():
    oot, tooie, out = (pathlib.Path(a).resolve() for a in sys.argv[1:4])
    world = out / "oot_tooie"
    if world.exists():
        shutil.rmtree(world)
    shutil.copytree(HERE / "oot_tooie", world, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(oot, world / "ocarina", ignore=SKIP)
    shutil.copytree(tooie, world / "tooie", ignore=SKIP)
    rename_game(world / "ocarina", "Ship of Harkinian")
    rename_game(world / "tooie", "Banjo-Tooie Recompiled")

    oot_version = json.loads((oot / "archipelago.json").read_text())["world_version"]
    mine = "[l for l in {0}.multiworld.get_unfilled_locations({0}.player) if isinstance(l, {1})]"
    change(world / "ocarina/__init__.py", [
        (f"\n    game = {json.dumps(GAME)}\n", "\n"),  # only the combined world is registered
    ])
    change(world / "ocarina/__init__.py", [
        (r"apworld_manifest = orjson\.loads\(.*?\)\.decode\(\"utf-8\"\)\)", ""),
        (r"apworld_manifest\[\"world_version\"\]", json.dumps(oot_version)),
        (r"\ndef launch_client\(.*", "\n"),
    ], regex=True)
    change(world / "ocarina/ItemPool.py", [
        (r"world\.multiworld\.get_unfilled_locations\(\s*world\.player\)", mine.format("world", "SohLocation")),
        (r"\A", "from .Locations import SohLocation\n"),
    ], regex=True)
    change(world / "ocarina/KeyShuffle.py", [
        (r"world\.multiworld\.get_unfilled_locations\(world\.player\)", mine.format("world", "SohLocation")),
        (r"\A", "from .Locations import SohLocation\n"),
    ], regex=True)

    change(world / "ocarina/Locations.py", [
        ("        can_reach = False\n", "        if not state.multiworld.worlds[self.player].ocarina_open(state):\n"
                                     "            return False\n        can_reach = False\n"),
    ])

    # Banjo-Tooie's choices for the rainbow bridge and Ganon's boss key (oot_tooie/win.py).
    choices = ("hag1", "jiggies", "medallions_and_jiggies", "minigame_hunt", "boss_hunt", "jinjo_family_rescue",
               "wonderwing_challenge", "token_hunt")
    text = """
    Hag 1 - Beat Hag 1 in Banjo-Tooie.
    Jiggies - Obtain the specified amount of Jiggies.
    Medallions and Jiggies - Obtain the specified amounts of both.
    Minigame Hunt - Win the specified amount of Banjo-Tooie's minigames.
    Boss Hunt - Beat the specified amount of Banjo-Tooie's world bosses.
    Jinjo Family Rescue - Complete the specified amount of Jinjo families.
    Wonderwing Challenge - All 15 minigames, 8 bosses and 9 Jinjo families.
    Token Hunt - Find the specified amount of Mumbo Tokens, which are shuffled into the item pool.
"""
    greg, lacs = "    Greg - Find Greg the Green Rupee.\n", "    - Tokens: Obtain the specified amount of Gold Skulltula Tokens.\n"
    change(world / "ocarina/Options.py", [
        (greg, greg + text[1:]),
        ("    option_greg = 7\n", "    option_greg = 7\n" + "".join(
            f"    option_{name} = {8 + i}\n" for i, name in enumerate(choices))),
        (lacs, lacs + re.sub(r"(?m)^    (.*?) - ", r"    - \1: ", text[1:])),
        ("    option_lacs_skull_tokens = 7\n", "    option_lacs_skull_tokens = 7\n" + "".join(
            f"    option_lacs_{name} = {8 + i}\n" for i, name in enumerate(choices))),
    ])
    change(world / "ocarina/LogicHelpers.py", [
        ("    return OptionFilter(RainbowBridge, RainbowBridge.option_always_open) \\\n",
         "    return bundle[1].gate_rule(\"rainbow_bridge\") \\\n"
         "         | OptionFilter(RainbowBridge, RainbowBridge.option_always_open) \\\n"),
        ("    return (OptionFilter(GanonsCastleBossKey, [",
         "    return bundle[1].gate_rule(\"ganons_castle_boss_key\") \\\n"
         "         | (OptionFilter(GanonsCastleBossKey, ["),
    ])
    add_shuffles(world)

    # Tooie's victory_condition is replaced by the same: which tokens there are, and what opens Hag 1.
    condition = r"if (?:self|world)(?:\.world)?\.options\.victory_condition\.value == VictoryCondition\.option_{}\b[^:]*:"
    for name, owner in (("Regions.py", "self"), ("Rules.py", "self.world"), ("__init__.py", "self")):
        change(world / "tooie" / name, [
            (condition.format(hunt) + r"(?=\s+(?:region_map|self\.\w+token_rules = |for location_name))",
             f"if {owner}.wants(\"{kind}\"):")
            for hunt, kind in (("minigame_hunt", "minigame"), ("boss_hunt", "boss"), ("jinjo_family_rescue", "jinjo"))
        ], regex=True)
    change(world / "tooie/Rules.py", [
        (r"        door_open = False\n        if self\.world\.options\.victory_condition.*?(?=\n\n        if self\.intended)",
         "        door_open = self.world.meets(\"hag1\", state)"),
        (condition.format("minigame_hunt") + r"\s+for location, rules.*?completion_condition\[self\.player\] = self\.victory_hag1"
         r"\n        else:\n.*?self\.victory_hag1\n",
         "for kind in (\"game\", \"boss\", \"jinjo\"):\n"
         "            for location, rules in getattr(self, f\"{kind}token_rules\", {}).items():\n"
         "                set_rule(self.world.multiworld.get_location(location, self.player), rules)\n"),
    ], regex=True)
    change(world / "tooie/__init__.py", [
        (r"if not self\.options\.open_hag1\.value and self\.options\.victory_condition\.value == VictoryCondition\.option_hag1:"
         r"\n(\s+)last_level_requirement = max\(last_level_requirement, 70\)",
         "last_level_requirement = max(last_level_requirement, self.wants(\"jiggy\"))"),
        (condition.format("token_hunt"), "if self.wants(\"token\"):"),
        *((rf"(in MumboToken{table}_table\.keys\(\):\n\s+item = )self\.create_item\(itemName\.MUMBOTOKEN\)",
           f"in MumboToken{table}_table.keys():\n                item = self.create_item(\"{token}\")")
          for table, token in (("Games", "Minigame Token"), ("Boss", "Boss Token"), ("Jinjo", "Jinjo Family Token"))),
    ], regex=True)

    change(world / "tooie/__init__.py", [
        (f"\n    game = {json.dumps(GAME)}\n", "\n"),
        ("\n    settings_key = \"banjo_tooie_recomp_options\"\n", "\n"),
        ("ap:worlds.banjo_tooie_recomp/", "ap:worlds.oot_tooie/tooie/"),
        ("from .Locations import LocationData,", "from .Locations import BanjoTooieLocation, LocationData,"),
        ("self.location_name_to_id", "BanjoTooieWorld.location_name_to_id"),
        # One place is kept for the item that opens the other game.
        ("len(self.multiworld.get_unfilled_locations(self.player))",
         f"len({mine.format('self', 'BanjoTooieLocation')}) - 1"),
    ])
    # Both worlds have an option "hint_clarity" and a region "Menu".
    for name in ("Hints.py", "Options.py"):
        change(world / "tooie" / name, [("hint_clarity", "signpost_hint_clarity")])
    change(world / "tooie/Names/regionName.py", [('"Menu"', '"Banjo Menu"')])

    with zipfile.ZipFile(out / "oot_tooie.apworld", "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(world.rglob("*")):
            if path.is_file():
                z.write(path, path.relative_to(out))


main()

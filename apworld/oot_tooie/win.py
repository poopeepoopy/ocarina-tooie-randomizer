"""What opens the rainbow bridge, Ganon's boss key and the fight with Hag 1, and what wins.

Each of the three gates is a set of needs, such as {"medallion": 6, "jiggy": 40}: how many
of a kind of item it takes. Everything a need counts is an item of this slot, so the seed's
logic, Ocarina and Tooie all count the same thing. The kinds and their items are also in
client/crossover_needs.cpp, and the games get the needs as text ("medallion:6,jiggy:40").

The options of Ocarina's own two gates are in ocarina/Options.py, where build.py adds the
Banjo-Tooie choices to them; the names below (HAG1 to TOKEN_HUNT) must match those.
"""
from Options import Choice, Range, Toggle, Visibility

from .ocarina.Enums import Items
from .tooie.Names import itemName

HAG1_BEATEN = "Victory over Hag 1"
BOSS_TOKEN = "Boss Token"
MINIGAME_TOKEN = "Minigame Token"
JINJO_TOKEN = "Jinjo Family Token"

STONES = [str(i) for i in (Items.KOKIRIS_EMERALD, Items.GORONS_RUBY, Items.ZORAS_SAPPHIRE)]
MEDALLIONS = [str(i) for i in (Items.FOREST_MEDALLION, Items.FIRE_MEDALLION, Items.WATER_MEDALLION,
                               Items.SPIRIT_MEDALLION, Items.SHADOW_MEDALLION, Items.LIGHT_MEDALLION)]
KINDS = {
    "hag1": [HAG1_BEATEN],
    "jiggy": [itemName.JIGGY],
    "minigame": [MINIGAME_TOKEN],
    "boss": [BOSS_TOKEN],
    "jinjo": [JINJO_TOKEN],
    "token": [itemName.MUMBOTOKEN],
    "stone": STONES,
    "medallion": MEDALLIONS,
    "reward": STONES + MEDALLIONS,
    "triforce": [str(Items.TRIFORCE_PIECE)],
}

# The choices that count Banjo-Tooie's things, by the end of their option names.
CHOICES = ("hag1", "jiggies", "medallions_and_jiggies", "minigame_hunt", "boss_hunt", "jinjo_family_rescue",
           "wonderwing_challenge", "token_hunt")


class CrossoverGoal(Choice):
    """What finishes the seed. Ganon is always the last fight.
    Ganon and Hag 1: beat Hag 1, then Ganon. Ganon's door stays sealed until Hag 1 is beaten.
    Ganon: beat Ganon. Hag 1 is skipped, unless the rainbow bridge or Ganon's boss key asks for it.
    Hag 1: beat Hag 1. Ganon is skipped.
    Triforce Hunt: find enough Triforce Pieces, in either game. How many there are is set by Ocarina's
    Triforce Hunt options. Both fights are skipped."""
    display_name = "Win Condition"
    option_ganon_and_hag1 = 0
    option_ganon = 1
    option_hag1 = 2
    option_triforce_hunt = 3
    alias_both = 0
    alias_ocarina_of_time = 1
    alias_banjo_tooie = 2
    default = 0


class Hag1Requirement(Choice):
    """What opens the fight with Hag 1. It does nothing if Hag 1 is skipped.
    Open: the fight is open as soon as you can get to it.
    Jiggies, Stones, Medallions, Dungeon Rewards: have the number set below.
    Medallions and Jiggies: have both numbers set below.
    Minigame Hunt, Boss Hunt, Jinjo Family Rescue: win minigames, beat Banjo-Tooie's world bosses, or
    complete Jinjo families, as many as set below.
    Wonderwing Challenge: all 15 minigames, 8 bosses and 9 Jinjo families.
    Token Hunt: find the number of Mumbo Tokens set below. They are shuffled into the item pool."""
    display_name = "Hag 1 Requirement"
    option_open = 0
    option_stones = 2
    option_medallions = 3
    option_dungeon_rewards = 4
    option_jiggies = 9
    option_medallions_and_jiggies = 10
    option_minigame_hunt = 11
    option_boss_hunt = 12
    option_jinjo_family_rescue = 13
    option_wonderwing_challenge = 14
    option_token_hunt = 15
    default = 0


class CrossoverHealthLink(Toggle):
    """Link and Banjo share their health: what one loses is gone for the other as well."""
    display_name = "Health Link"


def _amount(name: str, gate: str, what: str, top: int, default: int) -> type[Range]:
    return type(name, (Range,), {
        "__module__": __name__, "range_start": 1, "range_end": top, "default": default,
        "display_name": f"{gate} {what} Required",
        "__doc__": f"How many {what} the {gate} needs, if that is what it asks for.",
    })


AMOUNTS: dict[str, type[Range]] = {}
_GATES = (("rainbow_bridge", "Rainbow Bridge", 40), ("ganons_castle_boss_key", "Ganon's Boss Key", 55),
          ("hag1", "Hag 1 Fight", 70))
for _gate, _title, _jiggies in _GATES:
    for _key, _what, _top, _default in (
            ("jiggies", "Jiggies", 90, _jiggies), ("minigames", "Minigames", 15, 14), ("bosses", "Bosses", 8, 8),
            ("jinjo_families", "Jinjo Families", 9, 9), ("mumbo_tokens", "Mumbo Tokens", 100, 10),
            *((("stones", "Spiritual Stones", 3, 3), ("medallions", "Medallions", 6, 6),
               ("dungeon_rewards", "Dungeon Rewards", 9, 9)) if _gate == "hag1" else ())):
        _name = "".join(part.capitalize() for part in f"{_gate}_{_key}_required".split("_"))
        AMOUNTS[f"{_gate}_{_key}_required"] = globals()[_name] = _amount(_name, _title, _what, _top, _default)

# These worlds' own options for the same things. CrossoverGoal and the gates replace them.
REPLACED = ("triforce_hunt", "victory_condition", "open_hag1", "minigame_hunt_length", "boss_hunt_length",
            "jinjo_family_rescue_length", "token_hunt_length")


def hide(options: dict[str, type]) -> set[type]:
    hidden = {options[name] for name in REPLACED}
    for option in hidden:
        option.visibility = Visibility.none
    return hidden


def gate_needs(options, gate: str) -> dict[str, int] | None:
    """What a gate asks for, or None if it is one of Ocarina's own choices."""
    option = {"rainbow_bridge": "rainbow_bridge", "ganons_castle_boss_key": "ganons_castle_boss_key",
              "hag1": "hag1_requirement"}[gate]
    choice = getattr(options, option).current_key.removeprefix("lacs_")

    def amount(what: str) -> int:
        return getattr(options, f"{gate}_{what}_required").value

    if gate == "hag1":
        own = {"open": {}, "stones": {"stone": amount("stones")}, "medallions": {"medallion": amount("medallions")},
               "dungeon_rewards": {"reward": amount("dungeon_rewards")}}
        if choice in own:
            return own[choice]
    if choice not in CHOICES:
        return None
    return {
        "hag1": lambda: {"hag1": 1},
        "jiggies": lambda: {"jiggy": amount("jiggies")},
        # Ocarina's own amount goes to 7, for Greg.
        "medallions_and_jiggies": lambda: {"medallion": min(amount("medallions"), 6), "jiggy": amount("jiggies")},
        "minigame_hunt": lambda: {"minigame": amount("minigames")},
        "boss_hunt": lambda: {"boss": amount("bosses")},
        "jinjo_family_rescue": lambda: {"jinjo": amount("jinjo_families")},
        "wonderwing_challenge": lambda: {"minigame": 15, "boss": 8, "jinjo": 9},
        "token_hunt": lambda: {"token": min(amount("mumbo_tokens"), options.tokens_in_pool.value)},
    }[choice]()


def as_text(needs: dict[str, int] | None) -> str:
    return ",".join(f"{kind}:{count}" for kind, count in (needs or {}).items())

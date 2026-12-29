"""Ocarina's places and the rules to get to them, as Ship of Harkinian's own randomizer has them.

table.py, helpers.py and names.py are made from Ship's source by tools/ship_logic.py. This file
is what they need to know about the options, the items and the two ages.

Ship asks each rule once for the child and once for the adult. So does this: IsChild and IsAdult
are plain values while a rule is worked out, and the two answers are joined afterwards.
"""
import dataclasses
import math
from typing import TYPE_CHECKING

from BaseClasses import CollectionState
from rule_builder.rules import Has, HasFromList, Rule, True_

from ..ocarina.Enums import Ages, Events, Items, Locations, Regions, Tricks
from ..ocarina.Items import SohItem, progressive_items
from ..ocarina.Locations import SohLocation
from ..ocarina.LogicHelpers import (CanAffordSlot, CanWinTriforceHunt, HeartsAtLeast, IsAdult, IsChild,
                                    can_build_rainbow_bridge, can_trigger_lacs, has_bottle_count, key_to_ring)
from .entrances import EntranceShuffle
from .expressions import And, Expression, Not, Or, shared
from .helpers import Helpers
from .names import REGIONS as NAMES
from .table import REGIONS, SPIRIT

if TYPE_CHECKING:
    from ..ocarina import SohWorld

GAME = "Ocarina and Banjo-Tooie"

# Ship's items that have another name here.
ITEMS = {
    "BARINADE_SOUL": Items.BARINADES_SOUL, "BONGO_BONGO_SOUL": Items.BONGO_BONGOS_SOUL, "GANON_SOUL": Items.GANONS_SOUL,
    "GOHMA_SOUL": Items.GOHMAS_SOUL, "KING_DODONGO_SOUL": Items.KING_DODONGOS_SOUL, "MORPHA_SOUL": Items.MORPHAS_SOUL,
    "PHANTOM_GANON_SOUL": Items.PHANTOM_GANONS_SOUL, "TWINROVA_SOUL": Items.TWINROVAS_SOUL,
    "VOLVAGIA_SOUL": Items.VOLVAGIAS_SOUL, "BIGGORON_SWORD": Items.BIGGORONS_SWORD,
    "BROKEN_SWORD": Items.BROKEN_GORONS_SWORD, "EYEDROPS": Items.WORLDS_FINEST_EYEDROPS,
    "FIRE_ARROWS": Items.FIRE_ARROW, "ICE_ARROWS": Items.ICE_ARROW, "LIGHT_ARROWS": Items.LIGHT_ARROW,
    "GREG_RUPEE": Items.GREG_THE_GREEN_RUPEE, "GORON_RUBY": Items.GORONS_RUBY, "KOKIRI_EMERALD": Items.KOKIRIS_EMERALD,
    "ZORA_SAPPHIRE": Items.ZORAS_SAPPHIRE, "RUTOS_LETTER": Items.BOTTLE_WITH_RUTOS_LETTER,
    "SPEAK_DEKU": Items.DEKU_JABBER_NUT, "SPEAK_GERUDO": Items.GERUDO_JABBER_NUT, "SPEAK_GORON": Items.GORON_JABBER_NUT,
    "SPEAK_HYLIAN": Items.HYLIAN_JABBER_NUT, "SPEAK_KOKIRI": Items.KOKIRI_JABBER_NUT, "SPEAK_ZORA": Items.ZORA_JABBER_NUT,
    "CLIMB": Items.LINKS_CLIMB, "OPEN_CHEST": Items.OPEN_CHESTS, "STICKS": Items.DEKU_STICK_BAG, "NUTS": Items.DEKU_NUT_BAG,
}
PLAIN = {name.replace("_", ""): item for name, item in Items.__members__.items()}
STEPS = {item: (upgrade, step) for upgrade, items in progressive_items.items() for step, item in enumerate(items, 1)}

# What you have from the start unless the option shuffles it.
SHUFFLED = {
    "CLIMB": "shuffle_climb", "CRAWL": "shuffle_crawl", "OPEN_CHEST": "shuffle_open_chest", "FISHING_POLE": "shuffle_fishing_pole",
    **dict.fromkeys(("SPEAK_DEKU", "SPEAK_GERUDO", "SPEAK_GORON", "SPEAK_HYLIAN", "SPEAK_KOKIRI", "SPEAK_ZORA"), "shuffle_speak"),
    **dict.fromkeys(("OCARINA_A_BUTTON", "OCARINA_C_UP_BUTTON", "OCARINA_C_DOWN_BUTTON", "OCARINA_C_LEFT_BUTTON",
                     "OCARINA_C_RIGHT_BUTTON"), "shuffle_ocarina_buttons"),
}
BOUGHT = {Items.DEKU_SHIELD: Items.BUY_DEKU_SHIELD, Items.HYLIAN_SHIELD: Items.BUY_HYLIAN_SHIELD,
          Items.GORON_TUNIC: Items.BUY_GORON_TUNIC, Items.ZORA_TUNIC: Items.BUY_ZORA_TUNIC}

# Ship's events that the rest of the Ocarina world asks for by name, and what a shop also gives.
EVENTS = {
    "BUG_ACCESS": Events.CAN_ACCESS_BUGS, "FAIRY_ACCESS": Events.CAN_ACCESS_FAIRIES, "FISH_ACCESS": Events.CAN_ACCESS_FISH,
    "BLUE_FIRE_ACCESS": Events.CAN_ACCESS_BLUE_FIRE, "NUT_ACCESS": Events.CAN_FARM_NUTS, "STICK_ACCESS": Events.CAN_FARM_STICKS,
    "CAN_EMPTY_BIG_POES": Events.CAN_EMPTY_BIG_POES, "DELIVER_RUTOS_LETTER": Events.DELIVER_LETTER,
    "CARPET_MERCHANT": Events.CARPET_MERCHANT, "COULD_PLAY_BOWLING": Events.COULD_PLAY_BOWLING,
    "FREED_EPONA": Events.FREED_EPONA, "GAME_COMPLETED": Events.GAME_COMPLETED,
    "CHILD_SCARECROW": Events.CHILD_SCARECROW_UNLOCKED, "ADULT_SCARECROW": Events.ADULT_SCARECROW_UNLOCKED,
    "DEKU_TREE_CLEAR": Events.DEKU_TREE_COMPLETED, "DODONGOS_CAVERN_CLEAR": Events.DODONGOS_CAVERN_COMPLETED,
    "JABU_JABUS_BELLY_CLEAR": Events.JABU_JABUS_BELLY_COMPLETED, "FOREST_TEMPLE_CLEAR": Events.FOREST_TEMPLE_COMPLETED,
    "FIRE_TEMPLE_CLEAR": Events.FIRE_TEMPLE_COMPLETED, "WATER_TEMPLE_CLEAR": Events.WATER_TEMPLE_COMPLETED,
    "SPIRIT_TEMPLE_CLEAR": Events.SPIRIT_TEMPLE_COMPLETED, "SHADOW_TEMPLE_CLEAR": Events.SHADOW_TEMPLE_COMPLETED,
}
SOLD = {
    "BUG_ACCESS": (Items.BUY_BOTTLE_BUG,), "FAIRY_ACCESS": (Items.BUY_FAIRYS_SPIRIT,), "FISH_ACCESS": (Items.BUY_FISH,),
    "BLUE_FIRE_ACCESS": (Items.BUY_BLUE_FIRE,), "NUT_ACCESS": (Items.BUY_DEKU_NUTS5, Items.BUY_DEKU_NUTS10),
    "STICK_ACCESS": (Items.BUY_DEKU_STICK1,), "BUY_BOMBCHUS": (Items.BUY_BOMBCHUS10, Items.BUY_BOMBCHUS20),
}

# Ship's options that rules ask for, and the choice they ask about.
OPTIONS = {
    "RSK_BLUE_FIRE_ARROWS": "blue_fire_arrows", "RSK_SUNLIGHT_ARROWS": "sunlight_arrows",
    "RSK_ENABLE_BOMBCHU_DROPS": "bombchu_drops", "RSK_LOCK_OVERWORLD_DOORS": "lock_overworld_doors",
    "RSK_SHUFFLE_ADULT_TRADE": "shuffle_adult_trade_items", "RSK_SHUFFLE_BOSS_SOULS": "shuffle_boss_souls",
    "RSK_SKIP_SCARECROWS_SONG": "skip_scarecrows_song", "RSK_SKULLS_SUNS_SONG": "skulls_sun_song",
    "RSK_SLINGBOW_BREAK_BEEHIVES": "slingbow_break_beehives", "RSK_BIG_POE_COUNT": "big_poe_target_count",
    "RSK_DOOR_OF_TIME": "door_of_time", "RSK_FOREST": "closed_forest", "RSK_GERUDO_FORTRESS": "fortress_carpenters",
    "RSK_JABU_OPEN": "jabu_jabu", "RSK_KAK_GATE": "kakariko_gate", "RSK_MASK_QUEST": "complete_mask_quest",
    "RSK_MEDALLION_LOCKED_TRIALS": "medallion_locked_trials", "RSK_SELECTED_STARTING_AGE": "starting_age",
    "RSK_SHUFFLE_POTS": "shuffle_pots", "RSK_SHUFFLE_SCRUBS": "shuffle_scrubs", "RSK_SKIP_CHILD_ZELDA": "skip_child_zelda",
    "RSK_SKIP_EPONA_RACE": "skip_epona_race", "RSK_SLEEPING_WATERFALL": "sleeping_waterfall",
    "RSK_ZORAS_FOUNTAIN": "zoras_fountain", "RSK_KEYSANITY": "small_key_shuffle",
    "RSK_SHUFFLE_DUNGEON_ENTRANCES": "shuffle_dungeon_entrances", "RSK_SHUFFLE_BOSS_ENTRANCES": "shuffle_boss_entrances",
    "RSK_FISHSANITY_AGE_SPLIT": "pond_fish_age_split", "RSK_DECOUPLED_ENTRANCES": "decoupled_entrances", "RSK_MIX_BOSS_ENTRANCES": "mix_boss_entrances",
    "RSK_MIX_INTERIOR_ENTRANCES": "mix_interior_entrances", "RSK_MIX_OVERWORLD_ENTRANCES": "mix_overworld_entrances",
}
CHOICES = {
    "RO_AMMO_DROPS_ON": 1, "RO_BOSS_SOULS_ON_PLUS_GANON": "on_plus_ganons", "RO_DUNGEON_ITEM_LOC_ANYWHERE": "anywhere",
    "RO_DUNGEON_ITEM_LOC_ANY_DUNGEON": "any_dungeon", "RO_DUNGEON_ITEM_LOC_OVERWORLD": "overworld",
    "RO_DOOROFTIME_OPEN": "open", "RO_DOOROFTIME_SONGONLY": "song_only", "RO_CLOSED_FOREST_OFF": "off",
    "RO_CLOSED_FOREST_ON": "on", "RO_GF_CARPENTERS_FAST": "fast", "RO_GF_CARPENTERS_FREE": "free",
    "RO_GF_CARPENTERS_NORMAL": "normal", "RO_JABU_OPEN": "open", "RO_KAK_GATE_OPEN": "open", "RO_MASK_QUEST_COMPLETED": 1,
    "RO_AGE_ADULT": "adult", "RO_SHUFFLE_POTS_OFF": "off", "RO_SHUFFLE_POTS_OVERWORLD": "overworld", "RO_SCRUBS_OFF": "off",
    "RO_DUNGEON_ENTRANCE_SHUFFLE_OFF": "off", "RO_BOSS_ROOM_ENTRANCE_SHUFFLE_OFF": "off",
    "RO_BOSS_ROOM_ENTRANCE_SHUFFLE_FULL": "full", "RO_WATERFALL_OPEN": "open", "RO_ZF_CLOSED_CHILD": "closed_as_child", "RO_ZF_OPEN": "open",
}
# Ship's options that this world doesn't have yet: off.
OFF = {"RSK_SHUFFLE_CHEST_MINIGAME"}
TRICKS = {name.replace("_", ""): trick for name, trick in Tricks.__members__.items()}

KEYS = {
    "SCENE_FOREST_TEMPLE": Items.FOREST_TEMPLE_SMALL_KEY, "SCENE_FIRE_TEMPLE": Items.FIRE_TEMPLE_SMALL_KEY,
    "SCENE_WATER_TEMPLE": Items.WATER_TEMPLE_SMALL_KEY, "SCENE_SPIRIT_TEMPLE": Items.SPIRIT_TEMPLE_SMALL_KEY,
    "SCENE_SHADOW_TEMPLE": Items.SHADOW_TEMPLE_SMALL_KEY, "SCENE_BOTTOM_OF_THE_WELL": Items.BOTTOM_OF_THE_WELL_SMALL_KEY,
    "SCENE_GERUDO_TRAINING_GROUND": Items.TRAINING_GROUND_SMALL_KEY, "SCENE_THIEVES_HIDEOUT": Items.GERUDO_FORTRESS_SMALL_KEY,
    "SCENE_INSIDE_GANONS_CASTLE": Items.GANONS_CASTLE_SMALL_KEY,
}
TRIALS = {"TK_LIGHT_TRIAL": "Light", "TK_FOREST_TRIAL": "Forest", "TK_FIRE_TRIAL": "Fire", "TK_WATER_TRIAL": "Water",
          "TK_SHADOW_TRIAL": "Shadow", "TK_SPIRIT_TRIAL": "Spirit"}


@dataclasses.dataclass
class ReachedAs(Rule, game=GAME):
    """Whether one of the ages can be at a place, whichever age is asking."""
    region: str
    age: int

    def _instantiate(self, world: "SohWorld") -> Rule.Resolved:
        return self.Resolved(region=self.region, age=self.age, player=world.player,
                             caching_enabled=getattr(world, "rule_caching_enabled", False))

    class Resolved(Rule.Resolved):
        region: str
        age: int
        force_recalculate = True

        def _evaluate(self, state: CollectionState) -> bool:
            player = self.player
            if state._crossover_soh_stale[player]:
                asking = state._crossover_soh_age[player]
                state._crossover_soh_update_age_reachable_regions(player)
                state._crossover_soh_age[player] = asking
            reached = (state._crossover_soh_child_reachable_regions if self.age == Ages.CHILD
                       else state._crossover_soh_adult_reachable_regions)
            return state.multiworld.get_region(self.region, player) in reached[player]

        def region_dependencies(self) -> dict[str, set[int]]:
            return {self.region: {id(self)}}

        def __str__(self) -> str:
            return f"Can reach {self.region} as {'Child' if self.age == Ages.CHILD else 'Adult'} Link"


class Amount:
    """A number of things Link has, to compare with what a rule needs."""

    def __init__(self, at_least):
        self.at_least = at_least

    def __ge__(self, count):
        return True if count <= 0 else self.at_least(count)

    def __gt__(self, count):
        return self >= count + 1

    def __ne__(self, count):  # Only asked for a health of 1, and it can't be less.
        return self > count

    def __eq__(self, count):  # Only asked for all three stones.
        return self >= count

    def __mul__(self, by):
        return Amount(lambda count: self >= math.ceil(count / by))


class Logic(Helpers):
    """Ship's logic object, for one world. The names are Ship's."""

    def __init__(self, world: "SohWorld"):
        self.world, self.options = world, world.options
        self.known, self.rules, self.extra = {}, {}, {}
        self.IsChild = self.IsAdult = False
        self.region = None
        self.tricks = None if self.options.enable_all_tricks else set(self.options.tricks_in_logic.value)

    # Making expressions

    def rule(self, rule: Rule) -> Expression:
        key = repr(rule)
        self.rules.setdefault(key, rule)
        return Expression("is", key)

    def has(self, item, count=1):
        return self.rule(Has(str(item), count)) if count > 0 else True

    def any_of(self, *items):
        return Or(*(self.has(item) for item in items))

    def reached(self, region, age):
        return self.rule(ReachedAs(NAMES[region[3:]], age))

    def as_ages(self, condition):
        """What the condition is for the child and for the adult."""
        before, answers = (self.IsChild, self.IsAdult), []
        for child in (True, False):
            self.IsChild, self.IsAdult = child, not child
            answers.append(And(condition()))
        self.IsChild, self.IsAdult = before
        return answers

    def anywhere(self, region, condition):
        """That one of the ages can do it at this place."""
        child, adult = self.as_ages(condition)
        return Or(And(self.reached(region, Ages.CHILD), child), And(self.reached(region, Ages.ADULT), adult))

    def once(self, name, region, condition):
        """An event of its own for what the other age may have to do."""
        rule = self.anywhere(region, condition)
        if not isinstance(rule, Expression):
            return rule
        event = self.extra.setdefault((region, rule), f"{NAMES[region[3:]]}: {name} {len(self.extra) + 1}")
        return self.has(event)

    # Options

    def opt(self, name, choice=None):
        if name in OFF:
            return choice is not None and choice.endswith("_OFF")
        option = getattr(self.options, OPTIONS[name])
        return bool(option.value) if choice is None else option == CHOICES[choice]

    def num(self, name):
        return getattr(self.options, OPTIONS[name]).value

    def trick(self, name):
        trick = TRICKS.get(name[3:].replace("_", ""))
        if trick is None:
            return False
        if self.tricks is None or trick in self.tricks or str(trick) in self.tricks:
            return True
        # Universal Tracker shows what is possible with a trick that the seed doesn't ask for.
        return self.has(Items.GLITCHED) if self.world.using_ut else False

    def mq(self, dungeon):
        return False

    def trial_skipped(self, trial):
        return not any(TRIALS[trial] in str(needed) for needed in self.world.ganons_trials)

    # Items

    @shared
    def HasItem(self, name):
        name = name[3:]
        if name in SHUFFLED and not getattr(self.options, SHUFFLED[name]):
            return True
        if name.endswith("_BEAN_SOUL") and not self.options.shuffle_bean_souls:
            return True
        grab = int(bool(self.options.shuffle_grab))
        if name == "POWER_BRACELET":
            return self.has(Items.STRENGTH_UPGRADE, grab)
        if "BOMBCHU" in name:
            return self.BombchusEnabled()
        if "BOTTLE" in name:
            return self.HasBottle()
        if name == "GANONS_CASTLE_BOSS_KEY":  # With Hag 1 as part of the goal, Ganon's door also waits for that.
            return And(self.rule(self.world.gate_rule("ganon")),
                       Or(bool(self.options.triforce_hunt), self.has(Items.GANONS_CASTLE_BOSS_KEY)))
        if name == "MAGIC_BEAN":
            return self.any_of(Items.MAGIC_BEAN_PACK, Events.CAN_BUY_BEANS)
        if name in ("SKULL_MASK", "MASK_OF_TRUTH"):
            if self.options.complete_mask_quest:
                return And(self.has(Items.ZELDAS_LETTER), self.Get("LOGIC_KAKARIKO_GATE_OPEN"))
            return self.Get("LOGIC_BORROW_SKULL_MASK" if name == "SKULL_MASK" else "LOGIC_BORROW_RIGHT_MASKS")
        item = ITEMS.get(name) or PLAIN[name.replace("_", "")]
        if item in BOUGHT:
            return self.any_of(item, BOUGHT[item])
        if item == Items.GIANTS_KNIFE:
            return Or(self.has(item), self.Get("LOGIC_MEDIGORON"))
        if item in STEPS:
            upgrade, step = STEPS[item]
            return self.has(upgrade, step + (grab if upgrade == Items.STRENGTH_UPGRADE else 0))
        return self.has(item)

    @shared
    def Get(self, name):
        name = name[6:]
        return self.any_of(EVENTS.get(name, name), *SOLD.get(name, ()))

    def BombchusEnabled(self):
        return self.has(Items.BOMBCHU_BAG if self.options.bombchu_bag else Items.PROGRESSIVE_BOMB_BAG)

    def HasBottle(self):
        return self.rule(has_bottle_count(1))

    def SmallKeys(self, scene, count):
        @shared
        def small_keys(self, scene, count):
            key = KEYS.get(scene)
            if not key:  # The chest game's keys, which Ship doesn't shuffle yet.
                return False
            return Or(self.any_of(Items.SKELETON_KEY, key_to_ring[key]), self.has(key, count))
        return small_keys(self, scene, count)

    def CanAfford(self, location):
        return self.rule(CanAffordSlot(Locations(location)))

    def CanPlantBean(self, region, soul):
        """A child plants it, and then it is there for the adult."""
        if self.options.skip_planting_beans:
            return And(self.HasItem(soul), self.HasItem("RG_MAGIC_BEAN"))
        planted = self.once("bean", region, lambda: And(self.IsChild, self.HasItem(soul), self.HasItem("RG_MAGIC_BEAN")))
        grown = self.once("grown bean", region, lambda: self.IsAdult)
        return And(planted, grown)

    # Amounts

    def Hearts(self):
        return Amount(lambda count: self.rule(HeartsAtLeast(amount=count)))

    def EffectiveHealth(self):  # With normal damage each heart is two hits.
        return self.Hearts() * 2

    def timer(self, tunic):
        return Amount(lambda count: Or(self.CanUse(tunic), And(self.trick("RT_FEWER_TUNIC_REQUIREMENTS"), self.Hearts() * 8 >= count)))

    def FireTimer(self):
        return self.timer("RG_GORON_TUNIC")

    def WaterTimer(self):
        return self.timer("RG_ZORA_TUNIC")

    def GetGSCount(self):
        return Amount(lambda count: self.has(Items.GOLD_SKULLTULA_TOKEN, count))

    def StoneCount(self):
        return Amount(lambda count: self.rule(HasFromList(Items.KOKIRIS_EMERALD, Items.GORONS_RUBY, Items.ZORAS_SAPPHIRE, count=count)))

    def OcarinaButtons(self):
        if not self.options.shuffle_ocarina_buttons:
            return 5
        return Amount(lambda count: self.rule(HasFromList(
            Items.OCARINA_A_BUTTON, Items.OCARINA_CUP_BUTTON, Items.OCARINA_CDOWN_BUTTON, Items.OCARINA_CLEFT_BUTTON,
            Items.OCARINA_CRIGHT_BUTTON, count=count)))

    BigPoes = 0  # The game counts them. The seed only knows whether Link can kill one.

    # Places

    @property
    def AtDay(self):
        return self.has(Events.CHILD_CAN_PASS_TIME if self.IsChild else Events.ADULT_CAN_PASS_TIME)

    AtNight = AtDay

    def AnyAgeTime(self, condition, region=None):
        child, adult = self.as_ages(condition)
        return child if child == adult else self.once("way", region or self.region, condition)

    def bundle(self):
        return Regions(NAMES[self.region[3:]]), self.world

    def CanBuildRainbowBridge(self):
        return self.rule(can_build_rainbow_bridge(self.bundle()))

    def CanTriggerLACS(self):
        return self.rule(can_trigger_lacs(self.bundle()))

    # The Spirit Temple, where one age can lock the other out. The comments on it are in Ship's location_access.cpp.

    def SpiritCertainAccess(self, region):
        child_keys, child_back, adult_keys, adult_back, child, adult, back = SPIRIT[region]
        keys, back_keys = (child_keys, child_back) if self.IsChild else (adult_keys, adult_back)
        front = (child if self.IsChild else adult)(self)
        side = "CHILD" if self.IsChild else "ADULT"
        known = Or(self.Get(f"LOGIC_FORWARDS_SPIRIT_{side}"), Not(self.IsReverseAccessPossible()))
        scene = "SCENE_SPIRIT_TEMPLE"
        return Or(And(known, front, self.SmallKeys(scene, keys)),
                  And(self.Get(f"LOGIC_REVERSE_SPIRIT_{side}"), back(self), self.SmallKeys(scene, back_keys)),
                  And(front, back(self), self.SmallKeys(scene, max(keys, back_keys))))

    def SpiritShared(self, region, condition, any_age=False, *others):
        certain = self.as_ages(lambda: self.SpiritCertainAccess(region))
        can = self.as_ages(condition)
        places = [(region, condition), *zip(others[::2], others[1::2])]

        def in_other_universe():
            return Or(*(And((SPIRIT[place][4] if self.IsChild else SPIRIT[place][5])(self),
                            Or(Not(self.IsReverseAccessPossible()), SPIRIT[place][6](self)), there())
                        for place, there in places))

        in_other = self.as_ages(in_other_universe)
        now = 0 if self.IsChild else 1
        result = And(can[now], Or(certain[now], in_other[1 - now]))
        if any_age:
            result = Or(result, *(And(certain[age], can[age]) for age in (0, 1)))
        return result


def connect_ways(world: "SohWorld") -> None:
    """Lets the shuffled entrances lead where they lead now."""
    if world.entrance_shuffle:
        for way, entrance in world.ocarina_ways:
            name = NAMES[world.entrance_shuffle.leads_to[way][3:]]
            if name != entrance.connected_region.name:
                target = world.get_region(name)
                entrance.connected_region.entrances.remove(entrance)
                entrance.connected_region = target
                target.entrances.append(entrance)


def set_region_rules(world: "SohWorld") -> None:
    """Makes the ways between the places, and puts the locations and events there."""
    l = Logic(world)
    no_logic = bool(world.options.true_no_logic)
    exits, places, events = [], {}, []

    def add_event(region, name, item, rule):
        events.append((world.get_region(NAMES[region[3:]]), name, item, rule))

    for region, time_passes, here, checks, ways in REGIONS:
        l.region = region
        name = NAMES[region[3:]]
        if time_passes:
            for age, event in ((Ages.CHILD, Events.CHILD_CAN_PASS_TIME), (Ages.ADULT, Events.ADULT_CAN_PASS_TIME)):
                add_event(region, f"{name} {event}", event, l.reached(region, age))
        for event, rule in here:
            if event == "LOGIC_GAME_COMPLETED" and world.options.triforce_hunt:
                continue
            item = EVENTS.get(event[6:], event[6:])
            add_event(region, f"{name} {item}", item, l.anywhere(region, lambda: rule(l)))
        for location, rule in checks:
            if location in world.included_locations:
                places.setdefault(location, []).append((region, l.anywhere(region, lambda: rule(l))))
        for target, rule in ways:
            exits.append((region, target, *l.as_ages(lambda: rule(l))))

    root = "RR_ROOT"
    if world.options.triforce_hunt:
        add_event(root, "Triforce Hunt Completion", Events.GAME_COMPLETED, l.rule(CanWinTriforceHunt()))
    pedestal = "RR_TOT_BEYOND_DOOR_OF_TIME"
    add_event(pedestal, "Chamber of Sages", Events.TIME_TRAVEL, l.anywhere(pedestal, lambda: True))
    if Locations.ZR_MAGIC_BEAN_SALESMAN not in places:  # Then he sells his beans, for a price any wallet holds.
        add_event("RR_ZORAS_RIVER", "Magic Bean Salesman Shop", Events.CAN_BUY_BEANS, l.anywhere(
            "RR_ZORAS_RIVER", lambda: And(l.IsChild, l.HasItem("RG_SPEAK_HYLIAN"), l.HasItem("RG_CHILD_WALLET"))))
    timely = {region for region, time_passes, *_ in REGIONS if time_passes}
    for (region, rule), name in l.extra.items():
        add_event(region, name, name, rule)
    world.entrance_shuffle, world.ocarina_ways = None, []
    if EntranceShuffle.wanted(world.options):
        world.entrance_shuffle = EntranceShuffle(world, l, exits, places, events, timely)
        world.entrance_shuffle.roll()

    def finished(expression):
        if no_logic or expression is True:
            return True_()
        return None if expression is False else expression.rule(l.rules)

    for *way, child, adult in exits:
        parent, target = (NAMES[name[3:]] for name in way)
        here = Regions(parent)
        rule = finished(child if child == adult else Or(And(l.rule(IsChild(here)), child), And(l.rule(IsAdult(here)), adult)))
        if parent == NAMES["ROOT"]:
            # At first Link is only one of the ages.
            start = IsAdult if world.options.starting_age == "adult" else IsChild
            rule = start(Regions.ROOT) | Has(Events.TIME_TRAVEL)
        if rule is not None:
            entrance = world.create_entrance(world.get_region(parent), world.get_region(target), rule)
            if entrance:
                world.ocarina_ways.append((tuple(way), entrance))
    connect_ways(world)
    world.create_entrance(world.get_region(NAMES["ROOT_EXITS"]), world.get_region(NAMES["HYRULE_FIELD"]),
                          world.song_warp_rule((Regions.ROOT_EXITS, world)))

    for location, ways in places.items():
        # What can be got from more than one region belongs to none of them; its rule knows the ways.
        parent = ways[0][0] if len(ways) == 1 else root
        rule = finished(Or(*(way for _, way in ways)))
        if rule is None:
            raise ValueError(f"{location} can't be reached with these options")
        address = world.included_locations.pop(location).loc_id
        region = world.get_region(NAMES[parent[3:]])
        region.add_locations({location: address}, SohLocation)
        world.set_rule(world.get_location(location), rule)
    if world.included_locations:
        raise ValueError(f"Ship has no rules for {', '.join(map(str, world.included_locations))}")

    for region, name, item, expression in events:
        rule = finished(expression)
        if rule is not None:
            region.add_event(name, item, rule, SohLocation, SohItem)

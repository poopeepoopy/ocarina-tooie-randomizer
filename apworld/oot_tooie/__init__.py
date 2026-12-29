"""Ocarina of Time and Banjo-Tooie as one game: one slot, one item pool, one goal.

The two games' worlds are in the packages ocarina and tooie (see apworld/build.py).
This class is both of them at once; what it adds is the way between the games:

 * The seed says which game a new save starts in. The other one opens with
   an item: Saria's Note gets Mido out of the way to Ocarina, Banjo's House Key
   opens the door to Tooie.
 * A game's door is only in logic once you can walk to it, and once the character
   on its other side could walk back to theirs. That keeps you from being stuck
   in the second game.
"""
from dataclasses import dataclass, make_dataclass
from typing import Any, ClassVar

from BaseClasses import CollectionState, Item, ItemClassification, Location, Region
from Options import OptionGroup
from rule_builder.rules import False_, Has, HasAll, HasFromList, OptionFilter, Rule, True_
from settings import Bool, Group
from worlds.AutoWorld import WebWorld

from .ocarina import SohWorld
from .ocarina.Enums import Ages, Items as OcarinaItems, Regions as OcarinaRegions
from .ocarina.Items import SohItem, item_data_table as ocarina_items
from .ocarina.LogicHelpers import has_item
from .ocarina.Locations import SohLocation
from .ship import connect_ways
from .ocarina.Options import (ClosedForest, GanonsCastleBossKey, RainbowBridge, ShuffleOcarinaButtons, SohOptions,
                              TriforceHuntPiecesTotal,
                              TriforceHuntPiecesRequiredPercentage, soh_option_groups)
from .tooie import BanjoTooieWorld
from .tooie.Names import locationName, regionName
from .tooie.Options import BanjoTooieOptions, CrossoverStartingGame, TokensInPool, VictoryCondition, bt_option_groups
from .win import (AMOUNTS, BOSS_TOKEN, HAG1_BEATEN, JINJO_TOKEN, KINDS, MINIGAME_TOKEN, CrossoverGoal,
                  CrossoverHealthLink, Hag1Requirement, as_text, gate_needs, hide)

GAME = "Ocarina and Banjo-Tooie"

SARIAS_NOTE = "Saria's Note"
BANJOS_HOUSE_KEY = "Banjo's House Key"
# The same numbers as in include/crossover_api.h.
DOOR_ITEMS = {SARIAS_NOTE: 1239001, BANJOS_HOUSE_KEY: 1239002}
# The same numbers as in client/crossover_needs.cpp.
WIN_ITEMS = {HAG1_BEATEN: 1239003, BOSS_TOKEN: 1239004, MINIGAME_TOKEN: 1239005, JINJO_TOKEN: 1239006}
# Link's song from Banjo, which warps him to Banjo's yard, and the place where Banjo plays it for him.
BANJO_SONG = "Banjo's Song"
SONG_ITEMS = {BANJO_SONG: 1239007}
SONG_LOCATION, SONG_LOCATION_ID = "HF Song from Banjo", 1239102
OWN_ITEMS = {**DOOR_ITEMS, **WIN_ITEMS, **SONG_ITEMS}
HAG1_LOCATION = 1239101  # client/crossover_needs.h

OCARINA_ITEMS = {str(name) for name in ocarina_items}

START = "New Save"
OCARINA_YARD = str(OcarinaRegions.HYRULE_FIELD)  # in front of Banjo's house, on the ledge by Gerudo Valley
OCARINA_DOOR = "Banjo's House"  # inside it. With shuffled entrances its way in can be anywhere
TOOIE_DOOR = regionName.SM  # Saria's house, where Banjo's was in Spiral Mountain


@dataclass
class _Options(SohOptions, BanjoTooieOptions):
    crossover_goal: CrossoverGoal
    hag1_requirement: Hag1Requirement
    crossover_health_link: CrossoverHealthLink


CrossoverOptions = make_dataclass("CrossoverOptions", AMOUNTS.items(), bases=(_Options,))
CrossoverOptions.__module__ = __name__
HIDDEN = hide(CrossoverOptions.type_hints)


class CrossoverItem(Item):
    game = GAME


class CrossoverLocation(Location):
    game = GAME


class CrossoverSettings(Group):
    class AllowTrueNoLogic(Bool):
        """Allow Ocarina's true_no_logic option."""

    class DisableFillOverflow(Bool):
        """Fail instead of moving Ocarina's items that don't fit their own places to the item pool."""

    allow_true_no_logic: AllowTrueNoLogic | bool = False
    disable_fill_overflow: DisableFillOverflow | bool = False


def _groups() -> list[OptionGroup]:
    win = [CrossoverGoal, Hag1Requirement, *AMOUNTS.values(), TokensInPool,
           TriforceHuntPiecesTotal, TriforceHuntPiecesRequiredPercentage]
    groups = [OptionGroup("Crossover", [CrossoverStartingGame, CrossoverHealthLink]),
              OptionGroup("Win Condition, Rainbow Bridge, Boss Key and Hag 1",
                          [win[0], RainbowBridge, GanonsCastleBossKey, *win[1:]])]
    placed = {option for group in groups for option in group.options} | HIDDEN
    for game, games_groups in (("Ocarina", soh_option_groups), ("Banjo-Tooie", bt_option_groups)):
        for group in games_groups:
            if group.name == "Item & Location Options":
                continue  # Archipelago adds this one to every world itself
            options = [option for option in group.options if option not in placed]
            if options:
                groups.append(OptionGroup(f"{game}: {group.name}", options, group.start_collapsed))
    return groups


class CrossoverWeb(WebWorld):
    theme = "ice"
    option_groups = _groups()


class CrossoverWorld(SohWorld, BanjoTooieWorld):
    """Ocarina of Time and Banjo-Tooie as one game, joined by a door in each."""

    game = GAME
    web = CrossoverWeb()
    options_dataclass = CrossoverOptions
    options: CrossoverOptions
    settings: ClassVar[CrossoverSettings]
    origin_region_name = START

    item_name_to_id = {**{str(name): id for name, id in SohWorld.item_name_to_id.items()},
                       **BanjoTooieWorld.item_name_to_id, **OWN_ITEMS}
    location_name_to_id = {**{str(name): id for name, id in SohWorld.location_name_to_id.items()},
                           **BanjoTooieWorld.location_name_to_id, locationName.HAG1: HAG1_LOCATION,
                           SONG_LOCATION: SONG_LOCATION_ID}
    # Both games' rules look their groups up by name, so these keep their names.
    item_name_groups = {**SohWorld.item_name_groups, **BanjoTooieWorld.item_name_groups, "Door Items": set(DOOR_ITEMS),
                        "Tokens": {BOSS_TOKEN, MINIGAME_TOKEN, JINJO_TOKEN}}
    location_name_groups = {**SohWorld.location_name_groups, **BanjoTooieWorld.location_name_groups}
    assert not SohWorld.item_name_groups.keys() & BanjoTooieWorld.item_name_groups.keys()
    assert not SohWorld.location_name_groups.keys() & BanjoTooieWorld.location_name_groups.keys()

    def __init__(self, multiworld, player):
        super().__init__(multiworld, player)
        self.filler_from = None
        self.needs: dict[str, dict[str, int] | None] = {}

    # The way between the games

    @property
    def starts_in_tooie(self) -> bool:
        return self.options.crossover_starting_game == CrossoverStartingGame.option_banjo_tooie

    def ocarina_open(self, state: CollectionState) -> bool:
        """Every Ocarina location asks this. Ocarina's own regions are worked out as if you
        were already there, so the last part means "Link could walk back to the door"."""
        if not self.starts_in_tooie or state._crossover_soh_age[self.player] != Ages.null:
            return True
        return (state.has(SARIAS_NOTE, self.player)
                and state.can_reach_region(TOOIE_DOOR, self.player)
                and state.can_reach_region(OCARINA_DOOR, self.player))

    def tooie_open(self, state: CollectionState) -> bool:
        if self.starts_in_tooie:
            return True
        return (state.has(BANJOS_HOUSE_KEY, self.player)
                and state.can_reach_region(OCARINA_DOOR, self.player))

    # The rainbow bridge, Ganon's boss key, Hag 1 and the win

    def choose_needs(self) -> None:
        options, goal = self.options, self.options.crossover_goal
        self.needs = {gate: gate_needs(options, gate) for gate in ("rainbow_bridge", "ganons_castle_boss_key")}
        # Ganon is the last fight, so his door is sealed until Hag 1 is beaten.
        self.needs["ganon"] = {"hag1": 1} if goal == CrossoverGoal.option_ganon_and_hag1 else {}
        self.hag1_wanted = goal == CrossoverGoal.option_hag1 or any("hag1" in (n or {}) for n in self.needs.values())
        self.needs["hag1"] = gate_needs(options, "hag1") if self.hag1_wanted else None
        # The two worlds' own options for all this follow from it.
        options.triforce_hunt.value = int(goal == CrossoverGoal.option_triforce_hunt)
        options.victory_condition.value = VictoryCondition.option_minigame_hunt  # build.py: nothing reads it

    def wants(self, kind: str) -> int:
        """The most that any gate asks for of this kind."""
        return max((needs or {}).get(kind, 0) for needs in self.needs.values())

    def meets(self, gate: str, state: CollectionState) -> bool:
        needs = self.needs[gate]
        return needs is not None and all(state.has_from_list(KINDS[kind], self.player, count)
                                         for kind, count in needs.items())

    def gate_rule(self, gate: str) -> Rule:
        """The same for Ocarina's rules. False for a choice of Ocarina's own, which has its own rule."""
        needs = self.needs[gate]
        return False_() if needs is None else self.needs_rule(needs)

    @staticmethod
    def needs_rule(needs: dict[str, int]) -> Rule:
        rule = True_()
        for kind, count in needs.items():
            rule &= HasFromList(*KINDS[kind], count=count)
        return rule

    def banjo_in_yard(self, state: CollectionState) -> bool:
        """He is only there once his house key is found, or from the start if the seed starts with him."""
        return self.ocarina_open(state) and (
            self.starts_in_tooie or state.has(BANJOS_HOUSE_KEY, self.player))

    @classmethod
    def song_warp_rule(cls, bundle) -> Rule:
        """What Link needs to warp with Banjo's song. He may be any age, and the door may still be locked."""
        return cls.song_notes_rule(bundle) & Has(BANJO_SONG)

    @staticmethod
    def song_notes_rule(bundle) -> Rule:
        """What Link needs to play its notes, which Banjo's lesson waits for too (CrossoverBanjo.cpp)."""
        return has_item(OcarinaItems.FAIRY_OCARINA, bundle) & (
            OptionFilter(ShuffleOcarinaButtons, False)
            | HasAll(OcarinaItems.OCARINA_CUP_BUTTON, OcarinaItems.OCARINA_CLEFT_BUTTON,
                     OcarinaItems.OCARINA_CRIGHT_BUTTON))

    # Making the world

    def generate_early(self) -> None:
        if self.starts_in_tooie and self.options.closed_forest == ClosedForest.option_on:
            # Link has to be able to leave the forest with what Banjo can find for him.
            self.options.closed_forest.value = ClosedForest.option_deku_only
        self.choose_needs()
        SohWorld.generate_early(self)
        BanjoTooieWorld.generate_early(self)

    def create_regions(self) -> None:
        start = Region(START, self.player, self.multiworld)
        self.multiworld.regions.append(start)
        SohWorld.create_regions(self)
        BanjoTooieWorld.create_regions(self)
        hag1 = self.get_location(locationName.HAG1)
        if self.hag1_wanted:
            hag1.place_locked_item(self.create_item(HAG1_BEATEN))
        else:
            hag1.parent_region.locations.remove(hag1)
        field = self.get_region(OCARINA_YARD)
        song = CrossoverLocation(self.player, SONG_LOCATION, SONG_LOCATION_ID, field)
        notes = self.song_notes_rule((OcarinaRegions.HYRULE_FIELD, self)).resolve(self)
        self.register_rule_dependencies(notes)
        song.access_rule = lambda state: self.banjo_in_yard(state) and notes(state)
        field.locations.append(song)
        start.connect(self.get_region(str(OcarinaRegions.ROOT)), "Ocarina of Time")
        to_tooie = start.connect(self.get_region(regionName.MENU), "Banjo-Tooie", self.tooie_open)
        self.multiworld.register_indirect_condition(self.get_region(OCARINA_DOOR), to_tooie)

    def create_item(self, name: str, *args, **kwargs) -> Item:
        name = str(name)
        if name in OWN_ITEMS:
            return CrossoverItem(name, ItemClassification.progression, OWN_ITEMS[name], self.player)
        if name in OCARINA_ITEMS:
            return SohWorld.create_item(self, name, *args, **kwargs)
        return BanjoTooieWorld.create_item(self, name)

    def get_filler_item_name(self) -> str:
        return (self.filler_from or self.random.choice((SohWorld, BanjoTooieWorld))).get_filler_item_name(self)

    def create_items(self) -> None:
        # Each game fills its own number of places; Tooie leaves one for the item that opens the other game.
        self.filler_from = SohWorld
        SohWorld.create_items(self)
        self.filler_from = BanjoTooieWorld
        BanjoTooieWorld.create_items(self)
        self.filler_from = None
        self.multiworld.itempool.append(self.create_item(BANJO_SONG))
        self.multiworld.itempool.append(
            self.create_item(SARIAS_NOTE if self.starts_in_tooie else BANJOS_HOUSE_KEY))

    def generate_basic(self) -> None:
        """Shuffled entrances were tried with every item in hand, but some items have a place of their own, which may
        now be behind the item itself: then they are shuffled again. Ship's rules also have events for places these
        options never let Link into. Archipelago wants every location within reach, so those go."""
        shuffle = self.entrance_shuffle
        for _ in range(50):
            state = CollectionState(self.multiworld)
            for item in [*self.multiworld.itempool, *self.get_pre_fill_items()]:
                if item.player == self.player and item.advancement:
                    state.collect(item, True)
            state.sweep_for_advancements(self.get_locations())
            missing = [location for location in self.get_locations() if not location.can_reach(state)]
            if not shuffle or self.using_ut or (self.multiworld.has_beaten_game(state, self.player) and not any(
                    location.address for location in missing)):
                break
            shuffle.roll()
            connect_ways(self)
        for location in missing:
            if location.address is None and isinstance(location, SohLocation):
                location.parent_region.locations.remove(location)
        if shuffle:
            shuffle.write_spoiler()
        super().generate_basic()

    def set_rules(self) -> None:
        SohWorld.set_rules(self)
        BanjoTooieWorld.set_rules(self)
        self.set_completion_rule()

    def set_completion_rule(self, goal=None) -> None:
        if goal is None and self.options.crossover_goal == CrossoverGoal.option_hag1:
            goal = self.needs_rule({"hag1": 1})
        # Otherwise Ocarina's own: Ganon, whose door is sealed as long as Hag 1 is to be
        # beaten first, or the Triforce Hunt.
        SohWorld.set_completion_rule(self, goal)

    def get_pre_fill_state(self) -> CollectionState:
        # Ocarina places its songs, rewards and keys as if you had everything else,
        # which here includes the way into Ocarina.
        state = CollectionState(self.multiworld)
        for item in self.item_pool:
            state.collect(item, True)
        for item in self.multiworld.itempool:
            if item.player == self.player and item.advancement and not isinstance(item, SohItem):
                state.collect(item, True)
        for item in self.pre_fill_pool:
            state.collect(self.create_item(item), True)
        state.sweep_for_advancements(self.get_locations())
        return state

    def fill_slot_data(self) -> dict[str, Any]:
        tooie = BanjoTooieWorld.fill_slot_data(self)
        crossover = {name: getattr(self.options, name).value
                     for name in ("crossover_starting_game", "crossover_goal", "crossover_health_link")}
        triforce = {"triforce": self.triforce_pieces_required} if self.options.triforce_hunt else {}
        slot_data = {
            **SohWorld.fill_slot_data(self),
            "options": {
                **{name: value for name, value in tooie["options"].items() if name in BanjoTooieOptions.type_hints},
                **crossover,
                "crossover_hag1_needs": as_text(self.needs["hag1"]) if self.hag1_wanted else "never",
                "crossover_triforce_needs": as_text(triforce),
                # Which kinds of tokens the seed has: bit 0 minigames, 1 bosses, 2 Jinjo families.
                "crossover_token_kinds": sum(1 << bit for bit, kind in enumerate(("minigame", "boss", "jinjo"))
                                             if self.wants(kind)),
            },
            "custom_bt_data": tooie["custom_bt_data"],
            **crossover,
            "crossover_bridge_needs": as_text(self.needs["rainbow_bridge"]),
            "crossover_boss_key_needs": as_text(self.needs["ganons_castle_boss_key"]),
            "crossover_ganon_needs": as_text(self.needs["ganon"]),
        }
        # Ocarina knows only its own choices. The needs above come before these.
        if self.needs["rainbow_bridge"] is not None:
            slot_data["rainbow_bridge"] = RainbowBridge.option_vanilla
        if self.needs["ganons_castle_boss_key"] is not None:
            slot_data["ganons_castle_boss_key"] = GanonsCastleBossKey.option_lacs_vanilla
        return slot_data

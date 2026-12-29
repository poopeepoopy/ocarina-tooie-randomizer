"""Entrance shuffle, the way entrance.cpp of Ship of Harkinian does it.

A way is (from, to), by Ship's names. Each shuffled way gets another way's end. Until every way
of a pool has one, what is left over counts as reachable, and after each choice everything the
seed needs must still be within reach.
"""
from Options import OptionError
from rule_builder.rules import Has

from ..ocarina.Enums import Events
from .entrance_table import ENTRANCES, SCENES
from .expressions import And, Expression, Or
from .names import REGIONS as NAMES

CHILD, ADULT = 0, 1
FIELD, KOKIRI, KAKARIKO, TEMPLE = "RR_HYRULE_FIELD", "RR_KOKIRI_FOREST", "RR_KAKARIKO_VILLAGE", "RR_TEMPLE_OF_TIME"
ONE_WAY = ("OwlDrop", "Spawn", "WarpSong")
# Banjo's house, the way to Banjo-Tooie. Link neither starts there nor warps there.
BANJO = "RR_KF_SARIAS_HOUSE"
# Where only one age belongs outside, and the way out that leads there.
FORBIDDEN = {
    CHILD: {("RR_OGC_GREAT_FAIRY_FOUNTAIN", "RR_CASTLE_GROUNDS"), ("RR_GV_CARPENTER_TENT", "RR_GV_FORTRESS_SIDE"),
            ("RR_GANONS_CASTLE_ENTRYWAY", "RR_CASTLE_GROUNDS_FROM_GANONS_CASTLE")},
    ADULT: {("RR_HC_GREAT_FAIRY_FOUNTAIN", "RR_CASTLE_GROUNDS"), ("RR_HC_STORMS_GROTTO", "RR_CASTLE_GROUNDS")},
}
PRIORITIES = {
    "Bolero": (("RR_DMC_PAD_ENTRY",), ("OwlDrop", "WarpSong")),
    "Nocturne": (("RR_GRAVEYARD_WARP_PAD_REGION",), ONE_WAY),
    "Requiem": (("RR_DESERT_COLOSSUS", "RR_DESERT_COLOSSUS_OUTSIDE_TEMPLE"), ONE_WAY),
}
DUNGEONS = ("DEKU_TREE", "DODONGOS_CAVERN", "JABU_JABUS_BELLY", "FOREST_TEMPLE", "FIRE_TEMPLE", "WATER_TEMPLE",
            "SPIRIT_TEMPLE", "SHADOW_TEMPLE")


class Failed(Exception):
    pass


class Ways:
    """All of Ocarina, to search quickly. Every place is a region, an event or a location."""

    def __init__(self, logic, exits, places, events, passes_time):
        self.passes_time, self.time_travel = passes_time, str(Events.TIME_TRAVEL)
        self.known = {}
        self.names = {str(item) for _, _, item, _ in events}
        self.logic = logic
        with_items, without = {}, {}
        self.graphs = with_items, without
        self.to = {}
        for parent, target, child, adult in exits:
            if (parent, target) not in self.to:
                self.to[parent, target] = target
        for graph, items in zip(self.graphs, (True, False)):
            graph["exits"] = [(parent, target, tuple(self.plain(way, items) for way in ways))
                              for parent, target, *ways in exits]
            graph["events"] = [(str(item), self.plain(rule, items)) for _, _, item, rule in events]
            graph["places"] = [(name, self.plain(Or(*(way for _, way in ways)), items)) for name, ways in places.items()]
        for graph in self.graphs:
            graph["from"] = {}
            for parent, target, ways in graph["exits"]:
                graph["from"].setdefault(parent, []).append(((parent, target), ways))

    def plain(self, expression, items):
        """The rule with what the items decide filled in, as a function of the regions and events."""
        if not isinstance(expression, Expression):
            return expression
        key = expression, items
        if key not in self.known:
            text = self.write(self.fill(expression, items))
            self.known[key] = text if isinstance(text, bool) else eval(f"lambda c, a, e: {text}")
        return self.known[key]

    def fill(self, expression, items):
        if expression.kind != "is":
            return (And if expression.kind == "and" else Or)(*(self.fill(part, items) for part in expression.parts))
        rule = self.logic.rules[expression.parts]
        if hasattr(rule, "region") and hasattr(rule, "age"):
            return expression
        if isinstance(rule, Has) and rule.item_name in self.names:
            return expression
        return items

    def write(self, expression):
        if not isinstance(expression, Expression):
            return expression
        if expression.kind != "is":
            return "(" + f" {expression.kind} ".join(self.write(part) for part in expression.parts) + ")"
        rule = self.logic.rules[expression.parts]
        if isinstance(rule, Has):
            return f"{rule.item_name!r} in e"
        return f"{str(rule.region)!r} in {'c' if rule.age == 'child' else 'a'}"

    def search(self, loose=(), items=True, start=("RR_ROOT",)):
        """The regions as a child and as an adult, and the events. Loose are ways that lead there from the start."""
        graph = self.graphs[0 if items else 1]
        ways_from, to = graph["from"], self.to
        reached, events, waiting = (set(), set()), set(), [[], []]
        names = NAMES
        named = set(), set()

        def spread(age, regions):
            todo = [region for region in regions if region not in reached[age]]
            reached[age].update(todo)
            while todo:
                region = todo.pop()
                named[age].add(names[region[3:]])
                for way, rules in ways_from.get(region, ()):
                    target, rule = to[way], rules[age]
                    if rule is False or target is None or target in reached[age]:
                        continue
                    if rule is True:
                        reached[age].add(target)
                        todo.append(target)
                    else:
                        waiting[age].append((way, rule))

        first = ADULT if self.logic.options.starting_age == "adult" else CHILD
        for age in (CHILD, ADULT):
            spread(age, [*(start if age == first or not items else ()), *(region for region, ages in loose if age in ages)])
        pending = graph["events"]
        while True:
            size = len(events) + len(reached[0]) + len(reached[1])
            left = []
            for event in pending:
                if event[1] is True or event[1] and event[1](named[0], named[1], events):
                    events.add(event[0])
                elif event[1]:
                    left.append(event)
            pending = left
            if self.time_travel in events:
                spread(1 - first, start)
            for age in (CHILD, ADULT):
                again, waiting[age] = waiting[age], []
                for way, rule in again:
                    if to[way] not in reached[age]:
                        if rule(named[0], named[1], events):
                            spread(age, [to[way]])
                        else:
                            waiting[age].append((way, rule))
            if size == len(events) + len(reached[0]) + len(reached[1]):
                return reached, named, events

    def missing(self, found, wanted=None):
        """Which locations a search leaves out."""
        _, named, events = found
        out = {name for name, rule in self.graphs[0]["places"] if (wanted is None or name in wanted)
               and not (rule is True or rule and rule(named[0], named[1], events))}
        end = str(Events.GAME_COMPLETED)
        return out | {end} if end not in events and (wanted is None or end in wanted) else out


class Shuffle:
    def __init__(self, world, ways):
        self.world, self.random, self.ways, self.to = world, world.random, ways, ways.to
        self.options = {name: getattr(world.options, name).value for name in (
            "shuffle_dungeon_entrances", "shuffle_boss_entrances", "shuffle_ganons_tower_entrance",
            "shuffle_overworld_entrances", "shuffle_interior_entrances", "shuffle_thieves_hideout_entrances",
            "shuffle_grotto_entrances", "shuffle_owl_drops", "shuffle_warp_songs", "shuffle_overworld_spawns",
            "decoupled_entrances", "mix_dungeon_entrances", "mix_boss_entrances", "mix_overworld_entrances",
            "mix_interior_entrances", "mix_thieves_hideout_entrances", "mix_grotto_entrances")}
        self.kind, self.number, self.back, self.primary = {}, {}, {}, []
        for kind, there, back in ENTRANCES:
            way = there[:2]
            self.kind[way], self.number[way] = kind, there[2]
            self.primary.append(way)
            if back:
                self.kind[back[:2]], self.number[back[:2]] = kind, back[2]
                self.back[way], self.back[back[:2]] = back[:2], way
        self.coupled = not self.options["decoupled_entrances"]
        self.instead, self.shuffled = {}, set()  # The way whose end this way got.
        everything = ways.search()
        self.wanted = {str(Events.GAME_COMPLETED), *(name for name, _ in ways.graphs[0]["places"])} - ways.missing(everything)
        self.at_first = self.basics(())

    def of_kind(self, *kinds, both=False):
        ways = self.kind if both else self.primary
        return [way for way in ways if self.kind[way] in kinds and not (both and BANJO in way)]

    # What must hold

    def basics(self, loose):
        """What Link can count on before he has anything."""
        reached, _, _ = self.ways.search(loose, items=False, start=("RR_ROOT", "RR_CHILD_SPAWN", "RR_ADULT_SPAWN"))
        later = CHILD if self.world.options.starting_age == "adult" else ADULT
        return {
            name for name, holds in (
                ("start", any(place in ages for place in (KOKIRI, KAKARIKO) for ages in reached)),
                ("child time", not reached[CHILD].isdisjoint(self.ways.passes_time)),
                ("adult time", not reached[ADULT].isdisjoint(self.ways.passes_time)),
                ("temple", TEMPLE in reached[later])) if holds}

    def can_be_there(self, way, age, checked):
        """Whether an age could come to this way. Outside, both always could."""
        checked.add(way)
        kind = self.kind.get(way)
        if kind in ("WarpSong", "Overworld"):
            return True
        if kind == "OwlDrop":
            return age == CHILD
        if kind == "Spawn" and self.to[way] == "RR_KF_LINKS_HOUSE":
            return age == CHILD
        if kind == "Spawn" and self.to[way] == TEMPLE:
            return age == ADULT
        return any(self.can_be_there(before, age, checked) for before in self.leading_to.get(way[0], ())
                   if before not in checked)

    def ages_belong(self):
        self.leading_to = {}
        for way, target in self.to.items():
            if target:
                self.leading_to.setdefault(target, []).append(way)
        for way in self.kind:
            if way in self.shuffled and way not in self.instead:
                continue
            end = self.instead.get(way, way)
            for age, ways in FORBIDDEN.items():
                if end in ways and self.can_be_there(way, age, {self.back.get(end)}):
                    return False
        return True

    def holds(self, loose, kind=None):
        o = self.options
        outside = (o["shuffle_overworld_entrances"] or o["shuffle_interior_entrances"] == 2
                   or o["shuffle_grotto_entrances"] and self.world.options.closed_forest == "on"
                   or o["shuffle_thieves_hideout_entrances"] or o["shuffle_overworld_spawns"])
        if self.ways.missing(self.ways.search(loose), self.wanted):
            return False
        if self.coupled and not self.ages_belong():
            return False
        if outside and (kind is None or self.mixed or kind in ("SpecialInterior", "Overworld", "ThievesHideout", *ONE_WAY)):
            return self.at_first <= self.basics(loose)
        return True

    # One choice

    def fits(self, way, target, chosen):
        here, there = SCENES[way[0]], SCENES[target[1]]
        if here not in ("SCENE_ID_MAX", "SCENE_NONE", "SCENE_GROTTOS", "SCENE_GREAT_FAIRYS_FOUNTAIN_MAGIC",
                        "SCENE_GREAT_FAIRYS_FOUNTAIN_SPELLS"):
            if here == there or {here, there} == {"SCENE_HYRULE_CASTLE", "SCENE_OUTSIDE_GANONS_CASTLE"}:
                return False
        return self.kind[way] not in ONE_WAY or all(SCENES[self.to[other]] != there for other in chosen)

    def connect(self, way, target, free):
        """Free are the ends that nothing leads to yet, and who counts as able to get there. Gives back how to undo it."""
        undo = [(target, free.pop(target))]
        self.to[way], self.instead[way] = target[1], target
        if self.coupled and way in self.back:
            way_back, target_back = self.back[way], self.back[target]
            undo.append((way_back, free.pop(way_back)))
            self.to[target_back], self.instead[target_back] = way_back[1], way_back
        return undo

    def disconnect(self, way, target, free, undo):
        self.to[way] = None
        del self.instead[way]
        if self.coupled and way in self.back:
            self.to[self.back[target]] = None
            del self.instead[self.back[target]]
        free.update(undo)

    def loose(self, frees):
        return [(way[1], ages) for free in frees for way, ages in free.items() if ages]

    # A pool

    def hard_ones(self, pool, frees):
        """Those that not everyone can always use go first, while there is most to choose from."""
        others = [free for free in frees if free is not frees[-1]]
        reached, named, events = self.ways.search(self.loose(others))
        rules = {way: rule for way, rule in ((entry[0], entry[1]) for entries in self.ways.graphs[0]["from"].values()
                                             for entry in entries)}

        def easy(way):
            return all(way[0] in reached[age] and (rules[way][age] is True or
                       rules[way][age] and rules[way][age](named[0], named[1], events)) for age in (CHILD, ADULT))
        return [way for way in pool if not easy(way)], [way for way in pool if easy(way)]

    def place(self, way, targets, frees, chosen):
        free = frees[-1]
        for target in targets:
            if target not in free or not self.fits(way, target, chosen):
                continue
            undo = self.connect(way, target, free)
            if self.holds(self.loose(frees), self.kind[way]):
                chosen.append(way)
                return undo
            self.disconnect(way, target, free, undo)
        return None

    def fill(self, pool, targets, frees):
        free = frees[-1]
        groups = self.hard_ones(pool, frees)
        for _ in range(20):
            chosen, undos = [], []
            for group in groups:
                order = self.random.sample(group, len(group))
                for way in order:
                    if way in self.instead:
                        continue
                    undo = self.place(way, self.random.sample(targets, len(targets)), frees, chosen)
                    if undo is None:
                        break
                    undos.append((way, self.instead[way], undo))
                else:
                    continue
                break
            else:
                return
            for way, target, undo in reversed(undos):
                self.disconnect(way, target, free, undo)
        raise Failed

    # All of them

    def one_way_pools(self):
        o, extra = self.options, ("Overworld",)
        inside = ("Interior", "SpecialInterior", "GrottoGrave")
        pools = []
        if o["shuffle_owl_drops"]:
            pools.append(("OwlDrop", [way for way in self.of_kind("WarpSong", "OwlDrop", *extra, both=True)
                                      if way != ("RR_PRELUDE_OF_LIGHT_WARP", TEMPLE)], (CHILD,)))
        if o["shuffle_overworld_spawns"]:
            pools.append(("Spawn", self.of_kind(*ONE_WAY, *extra, *inside, both=True), (CHILD, ADULT)))
        if o["shuffle_warp_songs"]:
            pools.append(("WarpSong", self.of_kind(*ONE_WAY, *extra, *inside, both=True), (CHILD, ADULT)))
        return [(self.of_kind(kind), targets, ages) for kind, targets, ages in pools]

    def pools(self):
        o, mix = self.options, {}
        pools = {}

        def add(name, mixed, *kinds, both=False):
            ways = self.of_kind(*kinds, both=both)
            pools[name], mix[name] = ways, mixed
            if not self.coupled and not both:
                pools[f"{name} back"], mix[f"{name} back"] = [self.back[way] for way in ways], mixed

        tower = ("GanonTower",) if o["shuffle_ganons_tower_entrance"] else ()
        if o["shuffle_dungeon_entrances"]:
            add("Dungeon", o["mix_dungeon_entrances"], "Dungeon", *(["GanonDungeon"] if o["shuffle_dungeon_entrances"] == 2 else []))
        if o["shuffle_boss_entrances"] == 2:
            add("Boss", o["mix_boss_entrances"], "ChildBoss", "AdultBoss", *tower)
        elif o["shuffle_boss_entrances"]:
            add("ChildBoss", False, "ChildBoss")
            add("AdultBoss", False, "AdultBoss", *tower)
        if o["shuffle_interior_entrances"]:
            add("Interior", o["mix_interior_entrances"], "Interior",
                *(["SpecialInterior"] if o["shuffle_interior_entrances"] == 2 else []))
        if o["shuffle_thieves_hideout_entrances"]:
            add("ThievesHideout", o["mix_thieves_hideout_entrances"], "ThievesHideout")
        if o["shuffle_grotto_entrances"]:
            add("GrottoGrave", o["mix_grotto_entrances"], "GrottoGrave")
        if o["shuffle_overworld_entrances"]:
            add("Overworld", o["mix_overworld_entrances"], "Overworld", both=not (o["mix_overworld_entrances"] and self.coupled))
            if self.coupled:  # The river into Lake Hylia has no way back.
                pools["Overworld"] = [way for way in pools["Overworld"] if way in self.back]
        self.mixed = len({name.removesuffix(" back") for name in pools if mix[name]}) > 1
        if self.mixed:
            together = [way for name in pools if mix[name] for way in pools[name]]
            pools = {name: ways for name, ways in pools.items() if not mix[name]}
            pools["Mixed"] = together
        return pools

    def assumed_back(self, way):
        """Who counts as able to come out of this end, while it isn't chosen what leads there."""
        o, kind = self.options, self.kind[way]
        if not (self.mixed and (o["shuffle_overworld_entrances"] or o["shuffle_interior_entrances"] == 2)):
            if kind in ("Dungeon", "GrottoGrave") and self.back[way] != ("RR_SPIRIT_TEMPLE_ENTRYWAY", "RR_DESERT_COLOSSUS_OUTSIDE_TEMPLE"):
                return ()
            if kind == "Interior" and o["shuffle_interior_entrances"] == 2:
                return ()
        return CHILD, ADULT

    def run(self):
        both, o = (CHILD, ADULT), self.options
        pools, one_way = self.pools(), self.one_way_pools()
        for pool in [*pools.values(), *(pool for pool, _, _ in one_way)]:
            for way in pool:
                self.shuffled.update((way, self.back[way]) if way in self.back and self.coupled else (way,))
        for way in self.shuffled:
            self.to[way] = None
        open_pools = {}
        for name, pool in pools.items():
            free = open_pools[name] = {}
            for way in pool:
                free[way] = both
                if self.coupled and way in self.back:
                    free.setdefault(self.back[way], self.assumed_back(way))
        # One way entrances come first. All their targets count as reachable, so each is only used once.
        one_free = [{target: ages for target in targets} for _, targets, ages in one_way]
        if o["shuffle_warp_songs"]:
            self.priorities(one_way, one_free, list(open_pools.values()))
        for i, (pool, targets, _) in enumerate(one_way):
            left = [way for way in pool if way not in self.instead]
            for free in one_free:
                for used in [self.instead[way] for way in self.instead]:
                    free.pop(used, None)
            self.fill(left, targets, [*open_pools.values(), *one_free[i + 1:], one_free[i]])
            one_free[i].clear()
        for name, pool in pools.items():
            free = open_pools.pop(name)
            self.fill(pool, pool, [*open_pools.values(), free])
        self.blue_warps()
        if not self.holds(()):
            raise Failed

    def priorities(self, one_way, one_free, frees):
        """No other way leads to these places for sure."""
        o = self.options
        for song, (regions, kinds) in PRIORITIES.items():
            if song == "Requiem" and (o["shuffle_dungeon_entrances"] or o["shuffle_overworld_entrances"]):
                continue
            choices = [(way, i) for i, (pool, _, _) in enumerate(one_way) for way in pool
                       if self.kind[way] in kinds and way not in self.instead and way[0] != "RR_ADULT_SPAWN"
                       and (song != "Nocturne" or o["shuffle_dungeon_entrances"] or self.kind[way] == "WarpSong")]
            for way, i in self.random.sample(choices, len(choices)):
                targets = [target for target in one_way[i][1] if target[1] in regions]
                chosen = [other for other in self.instead if self.kind[other] == self.kind[way]]
                if self.place(way, targets, [*frees, *(free for free in one_free if free is not one_free[i]), one_free[i]], chosen):
                    break
            else:
                raise Failed

    def blue_warps(self):
        """The light after a boss leads out of the dungeon that the boss was in."""
        self.warps = []
        o = self.options
        if not o["shuffle_dungeon_entrances"] and not o["shuffle_boss_entrances"]:
            return
        table = [(f"RR_{name}_BOSS_ROOM", f"RR_{name}_ENTRYWAY") for name in DUNGEONS]
        if o["shuffle_ganons_tower_entrance"]:
            table.append(("RR_GANONS_TOWER_STAIRS_1", "RR_GANONS_CASTLE_ENTRYWAY"))
        only = lambda start, *kinds: next(way for way in self.kind if way[0] == start and self.kind[way] in kinds)
        boss_out = {only(room, "ChildBoss", "AdultBoss", "GanonTower"): only(out, "Dungeon", "GanonDungeon") for room, out in table}
        dungeon_out = {only(out, "Dungeon", "GanonDungeon"): only(room, "BlueWarp") for room, out in table}
        for room, _ in table:
            warp, door = only(room, "BlueWarp"), only(room, "ChildBoss", "AdultBoss", "GanonTower")
            target = self.instead.get(door, door)
            if self.coupled:
                while target in boss_out:
                    target = self.instead.get(boss_out[target], boss_out[target])
                target = dungeon_out.get(target, target)
            self.warps.append(warp)
            self.instead[warp], self.to[warp] = target, target[1]

    def overrides(self):
        """What the game gets, for each way: kind, number, number of the way back, and the same of the way it got."""
        out = []
        for way in self.kind:
            if way in self.shuffled or way in self.warps:
                target, back, target_back = self.instead[way], -1, -1
                if self.coupled and way in self.back:
                    back, target_back = self.number[self.back[way]], self.number[self.back[target]]
                out.append([KINDS[self.kind[way]], self.number[way], back, self.number[target], target_back])
        return out


# EntranceType in Ship's entrance.h.
KINDS = {kind: i for i, kind in enumerate((
    "None", "OwlDrop", "Spawn", "WarpSong", "BlueWarp", "Dungeon", "GanonDungeon", "DungeonReverse", "Boss", "BossReverse",
    "ChildBoss", "ChildBossReverse", "AdultBoss", "AdultBossReverse", "GanonTower", "Interior", "InteriorReverse",
    "SpecialInterior", "ThievesHideout", "ThievesHideoutReverse", "GrottoGrave", "GrottoGraveReverse", "Overworld"))}


class EntranceShuffle:
    """The shuffled entrances of one world. Leads to is where each way goes."""

    def __init__(self, world, *ocarina):
        self.world, self.ways = world, Ways(*ocarina)
        self.original = dict(self.ways.to)
        self.overrides, self.names = [], []
        self.leads_to = self.ways.to

    @staticmethod
    def wanted(options):
        return any(getattr(options, f"shuffle_{kind}") for kind in (
            "dungeon_entrances", "boss_entrances", "overworld_entrances", "interior_entrances", "thieves_hideout_entrances",
            "grotto_entrances", "owl_drops", "warp_songs", "overworld_spawns"))

    def roll(self):
        world = self.world
        known = world.passthrough.get("entrances") if world.using_ut else None
        if known is not None:
            numbers = {number: way for _, *ends in ENTRANCES for *way, number in filter(None, ends)}
            for _, number, _, target, _ in known:
                self.leads_to[tuple(numbers[number])] = numbers[target][1]
            self.overrides = known
            return
        for _ in range(100):
            self.leads_to.clear()
            self.leads_to.update(self.original)
            shuffle = Shuffle(world, self.ways)
            try:
                shuffle.run()
            except Failed:
                continue
            self.overrides = shuffle.overrides()
            self.names = [(way, shuffle.instead[way]) for way in shuffle.kind if way in shuffle.shuffled]
            return
        raise OptionError(f"{world.player_name}: found no way to shuffle the entrances with these options")

    def write_spoiler(self):
        for ways in self.names:
            self.world.multiworld.spoiler.set_entrance(
                *(f"{NAMES[start[3:]]} -> {NAMES[end[3:]]}" for start, end in ways), "entrance", self.world.player)

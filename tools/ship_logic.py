#!/usr/bin/env python3
"""Turns Ship of Harkinian's own randomizer logic (C++) into rules for our Archipelago world.

    python3 tools/ship_logic.py SHIP_SOURCE APWORLD_ENUMS

SHIP_SOURCE is the patched source of Ship of Harkinian, APWORLD_ENUMS the file Enums.py of the
Ocarina world. Writes helpers.py, table.py and names.py in apworld/oot_tooie/ship; run it again
after a change to Ship's logic. What reads them is apworld/oot_tooie/ship/__init__.py.
"""
import difflib
import re
import sys
from pathlib import Path

SOURCE = Path(sys.argv[1]) / "soh/soh/Enhancements/randomizer"
ENUMS = Path(sys.argv[2]).read_text()
OUT = Path(__file__).resolve().parent.parent / "apworld/oot_tooie/ship"
HEADER = '"""Made by tools/ship_logic.py from Ship of Harkinian\'s source. Don\'t edit it by hand."""\n'

# These are written by hand in ship/__init__.py: they read the save, or need more than one age.
BY_HAND = {"HasItem", "CanDoGlitch", "CanEquipSwap", "EffectiveHealth", "Hearts", "FireTimer", "WaterTimer", "SmallKeys",
           "BottleCount", "HasBottle", "OcarinaButtons", "StoneCount", "MedallionCount", "DungeonCount", "GetGSCount",
           "CanBuildRainbowBridge", "CanTriggerLACS", "Get", "BombchusEnabled", "Logic", "Set", "HasProjectile"}

TOKEN = re.compile(r"""\s+|//[^\n]*|/\*.*?\*/|(?P<t>"(?:\\.|[^"\\])*"|0x[0-9A-Fa-f]+|\d+|[A-Za-z_]\w*
                       |->|::|\|\||&&|<=|>=|==|!=|<<|>>|\[\[|\]\]|[-+*/%!<>=?:;,.()\[\]{}&])""", re.S | re.X)


def tokens(text):
    text = text.replace("Rando::", "")
    out, at = [], 0
    while at < len(text):
        match = TOKEN.match(text, at)
        if not match:
            raise SyntaxError(text[at:at + 60])
        if match["t"]:
            out.append(match["t"])
        at = match.end()
    return out


class Parser:
    def __init__(self, text, members=()):
        self.t, self.i, self.members, self.switches = tokens(text), 0, members, 0

    def peek(self, ahead=0):
        return self.t[self.i + ahead] if self.i + ahead < len(self.t) else None

    def take(self, expected=None):
        token = self.peek()
        if expected is not None and token != expected:
            raise SyntaxError(f"expected {expected}, found {token}: {' '.join(self.t[max(0, self.i - 20):self.i + 10])}")
        self.i += 1
        return token

    def has(self, token):
        if self.peek() == token:
            self.i += 1
            return True
        return False

    # Expressions

    def expr(self):
        condition = self.either()
        if self.has("?"):
            yes = self.expr()
            self.take(":")
            return f"pick({condition}, {yes}, {self.expr()})"
        return condition

    def chain(self, sign, name, part):
        parts = [part()]
        while self.has(sign):
            parts.append(part())
        return parts[0] if len(parts) == 1 else f"{name}({', '.join(parts)})"

    def either(self):
        return self.chain("||", "Or", self.both)

    def both(self):
        return self.chain("&&", "And", self.compare)

    def compare(self):
        left = self.number()
        if self.peek() in ("<", ">", "<=", ">=", "==", "!="):
            sign = self.take()
            return f"({left} {sign} {self.number()})"
        return left

    def number(self):
        left = self.unary()
        while self.peek() in ("+", "*"):
            sign = self.take()
            left = f"({left} {sign} {self.unary()})"
        return left

    def unary(self):
        if self.has("!"):
            return f"Not({self.unary()})"
        return self.postfix()

    def args(self, end=")"):
        out = []
        while not self.has(end):
            out.append(self.expr())
            self.has(",")
        return out

    def block_lambda(self):
        self.take("]")
        if self.has("("):
            self.take(")")
        self.take("{")
        self.take("return")
        body = self.expr()
        self.take(";")
        self.take("}")
        return f"lambda: {body}"

    def postfix(self):
        token = self.take()
        if token == "(":
            if self.peek() == "bool" and self.peek(1) == ")":
                self.i += 2
                return self.unary()
            value = self.expr()
            self.take(")")
        elif token == "[":
            return self.block_lambda()
        elif token in ("true", "false"):
            return token.capitalize()
        elif token[0].isdigit():
            return token
        elif token == "Region" and self.peek() == "::":
            self.i += 1
            return self.postfix()
        elif token == "areaTable":
            self.take("[")
            region = self.expr()
            self.take("]")
            self.take(".")
            name = self.take()
            self.take("(")
            return f"l.{name}({', '.join(self.args() + [region])})"
        else:
            value = self.name(token)
        return value

    def name(self, token):
        if token == "logic" and self.has("->"):
            token = self.take()
            if self.has("("):
                return f"l.{token}({', '.join(self.args())})"
            return f"l.{token}"
        if token == "ctx" and self.has("->"):
            return self.context()
        if self.has("("):
            return f"l.{token}({', '.join(self.args())})"
        if token in ("IsChild", "IsAdult", "AtDay", "AtNight"):
            return f"l.{token}"
        if re.match(r"ED_", token):
            return str(DISTANCES.index(token))
        if token.startswith("RC_"):
            return repr(names[token])
        if re.match(r"[A-Z]+_", token) or token in ("DEKU_TREE",):
            return f'"{token}"'
        return token

    def context(self):
        what = self.take()
        self.take("(")
        args = self.args()
        kind = {"GetOption": "opt", "GetTrickOption": "trick", "GetDungeon": "mq", "GetTrial": "trial_skipped"}[what]
        if kind in ("mq", "trial_skipped"):
            self.take("->")
            asked = self.take()
            self.take("(")
            self.take(")")
            text = f"l.{kind}({args[0]})"
            return f"Not({text})" if asked == "IsVanilla" else text
        if kind == "opt" and self.has("."):
            asked = self.take()
            self.take("(")
            wanted = self.args()
            if asked == "Get":
                return f"l.num({args[0]})"
            text = f"l.opt({args[0]}, {wanted[0]})"
            return f"Not({text})" if asked == "IsNot" else text
        for more in ([".", "Get", "(", ")"], ["!=", "0"]):
            if self.t[self.i:self.i + len(more)] == more:
                self.i += len(more)
        return f"l.{kind}({args[0]})"

    # Statements, for the functions in logic.cpp

    def body(self, indent, end="}"):
        """The statements up to the end, as Python lines."""
        out, pad = [], "    " * indent
        while self.peek() not in (end, "case", "default"):
            if self.has("[["):
                self.take("fallthrough")
                self.take("]]")
                self.take(";")
            elif self.has("break"):
                self.take(";")
                out.append(f"{pad}{self.current} = None")
            elif self.has("return"):
                out.append(f"{pad}return Or(o, And(g, {self.expr()}))")
                self.take(";")
            elif self.peek() in ("SPDLOG_ERROR", "SPDLOG_INFO", "assert"):
                while self.take() != ";":
                    pass
            elif self.has("if"):
                self.take("(")
                condition = self.expr()
                self.take(")")
                self.take("{")if self.peek() == "{" else None
                braces = self.t[self.i - 1] == "{"
                self.take("return")
                value = self.take()
                self.take(";")
                if braces:
                    self.take("}")
                if value == "true":
                    out.append(f"{pad}o = Or(o, And(g, {condition}))")
                elif value == "false" and condition.startswith("Not("):
                    out.append(f"{pad}g = And(g, {condition[4:-1]})")
                else:
                    assert value == "false"
                    out.append(f"{pad}g = And(g, Not({condition}))")
            elif self.has("switch"):
                out += self.switch(indent)
            elif self.peek() == "bool":
                self.i += 1
                name = self.take()
                self.take("=")
                out.append(f"{pad}{name} = {self.expr()}")
                self.take(";")
            elif self.peek(1) == "=":
                name = self.take()
                self.take("=")
                out.append(f"{pad}{name} = {self.expr()}")
                self.take(";")
            else:
                raise SyntaxError(" ".join(self.t[self.i:self.i + 20]))
        return out

    def switch(self, indent):
        """state: False until the case is found, True while falling through, None once it is done."""
        pad, outer = "    " * indent, getattr(self, "current", None)
        self.switches += 1
        state = self.current = f"s{self.switches}"
        self.take("(")
        value = self.expr()
        self.take(")")
        self.take("{")
        out = [f"{pad}{state} = False"]
        while not self.has("}"):
            cases, default = [], False
            while self.peek() in ("case", "default"):
                if self.take() == "case":
                    cases.append(self.name(self.take()))
                else:
                    default = True
                self.take(":")
            test = f"{state} is not None" if default else \
                f"{state} or {state} is not None and {value} in ({', '.join(cases)},)"
            out += [f"{pad}if {test}:", f"{pad}    {state} = True", *self.body(indent + 1)]
        self.current = outer
        return out


DISTANCES = re.findall(r"RANDO_ENUM_ITEM\((ED_\w+)\)", (SOURCE / "randomizerEnums/RandomizerMiscEnums.h").read_text())


def closing(text, at):
    """The place of the bracket that closes the one at this place."""
    depth, quoted = 0, False
    while True:
        if text[at] == '"' and text[at - 1] != "\\":
            quoted = not quoted
        elif not quoted:
            if text.startswith("//", at):
                at = text.index("\n", at)
            elif text[at] in "([{":
                depth += 1
            elif text[at] in ")]}":
                depth -= 1
                if depth == 0:
                    return at
        at += 1


def split(text):
    """The arguments of a call."""
    out, start, at = [], 0, 0
    while at < len(text):
        if text.startswith("//", at):
            at = text.index("\n", at)
        elif text[at] in "([{":
            at = closing(text, at)
        elif text[at] == '"':
            at = text.index('"', at + 1)
        elif text[at] == ",":
            out.append(text[start:at])
            start = at + 1
        at += 1
    out.append(text[start:])
    return [re.sub(r"//[^\n]*", "", part).strip() for part in out]


def helpers():
    source, header = (SOURCE / "logic.cpp").read_text(), (SOURCE / "logic.h").read_text()
    out = [HEADER, "from .expressions import And, Not, Or, pick, shared\n\n\nclass Helpers:"]
    end = source.index("std::map<RandomizerGet, uint32_t> Logic::RandoGetToEquipFlag")
    again = source.index("bool Logic::IsFireLoopLocked")
    parts = source[:end] + source[again:source.index("void Logic::Reset(")]
    for match in re.finditer(r"^bool Logic::(\w+)\(", parts, re.M):
        name = match[1]
        if name in BY_HAND:
            continue
        stop = closing(parts, match.end() - 1)
        start = parts.index("{", stop)
        declared = re.search(rf"bool {name}\((.*?)\);", header, re.S)[1]
        args, names = [], split(parts[match.end():stop])
        for arg, own in zip(split(declared), names):
            if arg:
                left, _, default = arg.partition("=")
                default = default.strip()
                default = str(DISTANCES.index(default)) if default.startswith("ED_") else default.capitalize()
                args.append(own.split()[-1] + (f"={default}" if default else ""))
        parser = Parser(parts[start + 1:closing(parts, start)] + "}")
        lines = parser.body(2)
        if len(lines) == 1:
            lines = [lines[0].replace("return Or(o, And(g, ", "return ")[:-2]]
        else:
            lines = ["        g, o = True, False", *lines]
        out += [f"    @shared\n    def {name}({', '.join(['l', *args])}):", *lines, ""]
    (OUT / "helpers.py").write_text("\n".join(out).rstrip() + "\n")


def enum(name):
    body = re.search(rf"class {name}\(StrEnum\):\n(.*?)(?=\nclass |\Z)", ENUMS, re.S)[1]
    return dict(re.findall(r'^    (\w+)\s*=\s*"(.*)"', body, re.M))


# Archipelago's names that differ from Ship's.
RENAMED = {"RC_DEKU_TREE_MQ_2F_GRASS_1": "Deku Tree MQ 2F Grass 1", "RC_DEKU_TREE_MQ_2F_GRASS_2": "Deku Tree MQ 2F Grass 2",
           "RC_HC_NL_TREE_1": "HC NL Tree Near Guards 1", "RC_HC_NL_TREE_2": "HC NL Tree Near Guards 2",
           "RC_HF_NEAR_KAK_TREE": "HF Tree Outside Kakariko"}


def locations():
    """Archipelago's name for each of Ship's locations, and the bushes, which it doesn't have."""
    plain = lambda text: re.sub("[^a-z0-9]", "", text.lower())
    known, endings = set(enum("Locations").values()), {}
    for name in known:
        words = name.split(" ")
        for i in range(len(words)):
            endings.setdefault(" ".join(words[i:]), []).append(name)
    names, bushes = dict(RENAMED), {}
    for path in sorted(SOURCE.glob("*.cpp")):
        text = path.read_text()
        for match in re.finditer(r"locationTable\[(RC_\w+)\]\s*=\s*Location::(\w+)\(", text):
            rc, kind = match[1], match[2]
            args = split(text[match.end():closing(text, match.end() - 1)])
            labels = [arg[1:-1].replace('\\"', '"') for arg in args if arg.startswith('"')]
            if rc in names:
                continue
            if kind == "Bush":
                area = {"RCAREA_HYRULE_FIELD": "HF", "RCAREA_ZORAS_FOUNTAIN": "ZF"}[args[2]]
                bushes[rc] = names[rc] = f"{area} {labels[0]}"
                continue
            for label in reversed(labels):
                found = [label] if label in known else endings.get(label, [])
                if found:
                    mq = "_MQ_" in rc
                    names[rc] = max(found, key=lambda name: (
                        (" MQ " in name) == mq, rc.startswith("RC_GY_") and name.startswith("Graveyard"),
                        difflib.SequenceMatcher(None, plain(rc[3:]), plain(name)).ratio(), name))
                    break
    return names, bushes


def regions(names):
    old, rows, enum_rows, used, events = enum("Regions"), [], {}, set(), set()
    for path in [SOURCE / "location_access/root.cpp", *sorted(SOURCE.glob("location_access/*/*.cpp"))]:
        text = path.read_text()
        for match in re.finditer(r"areaTable\[(RR_\w+)\]\s*=\s*Region\(", text):
            key = match[1][3:]
            args = split(text[match.end():closing(text, match.end() - 1)])
            label, scene, passes = args[0][1:-1], args[1], ""
            if args[2].startswith("TIME_"):
                passes = args[2] == "TIME_PASSES"
                args = args[:2] + args[4:]
            else:
                passes = scene in TIME_PASSES
            name = old.get(key, label)
            if name in used:
                name = key.replace("_", " ").title()
            assert name not in used, name
            used.add(name)
            enum_rows[key] = name
            events_, places, exits = [], [], []
            for part, macro, into in ((args[2], "EVENT_ACCESS", events_), (args[3], "LOCATION", places), (args[4], "ENTRANCE", exits)):
                for item in re.finditer(rf"^\s*{macro}\(", part, re.M):
                    what, rule = split(part[item.end():closing(part, item.end() - 1)])[:2]
                    rule = re.sub(r"//[^\n]*", "", rule)
                    if what == "RC_TRIFORCE_COMPLETED":
                        continue
                    if macro == "LOCATION" and what not in names and what != "RC_GANON":
                        continue
                    rule = re.sub(r"GetCheckPrice\((\w*)\)\s*<=\s*GetWalletCapacity\(\)",
                                  lambda price: f"logic->CanAfford({price[1] or what})", rule)
                    parser = Parser(rule)
                    code = parser.expr()
                    assert parser.peek() in (None, ";"), (what, parser.t[parser.i:])
                    if what == "RC_GANON":
                        events_.append(("LOGIC_GAME_COMPLETED", code))
                    else:
                        into.append((names[what] if macro == "LOCATION" else what, code))
            rows.append((match[1], passes, events_, places, exits))
    out = [HEADER, "from .expressions import And, Not, Or, pick\n\n# Region, whether time passes there, events, locations and exits.\nREGIONS = ["]
    for key, passes, *lists in rows:
        out.append(f'    ("{key}", {passes},')
        for i, rules in enumerate(lists):
            end = ")," if i == 2 else ","
            if rules:
                out += ["     ["] + [f"         ({what!r}, lambda l: {code})," for what, code in rules] + [f"     ]{end}"]
            else:
                out.append(f"     []{end}")
    (OUT / "table.py").write_text("\n".join(out) + "\n]\n")
    return enum_rows


access = (SOURCE / "location_access.cpp").read_text()
TIME_PASSES = set(re.findall(r"case (SCENE_\w+):", re.search(
    r"case SCENE_FISHING_POND:\s*return false;(.*?)return true;", access, re.S)[1]))


def spirit():
    """What Ship knows of who can be kept out of the Spirit Temple's shared rooms."""
    body = access[access.index("Region::spiritLogicData = {"):access.index("bool SpiritCertainAccess")]
    out = ["\n# Keys for a child, a child coming from the boss, an adult, an adult coming from the boss,",
           "# and what each of the three ways in needs.", "SPIRIT = {"]
    for match in re.finditer(r"^    \{(RR_\w+),\s*\{", body, re.M):
        parts = split(body[match.end():closing(body, match.end() - 1)])
        rules = [Parser(part).postfix().replace("lambda:", "lambda l:", 1) for part in parts[4:7]]
        out.append(f'    "{match[1]}": ({", ".join(parts[:4])},')
        out += [f"        {rule}," for rule in rules] + ["    ),"]
    return "\n".join(out) + "\n}\n"


def tricks(used):
    """Ship's own names and descriptions of the tricks that Archipelago's world doesn't have."""
    known = {name.replace("_", "") for name in enum("Tricks")}
    text = (SOURCE / "settings.cpp").read_text() + (SOURCE / "tricks.cpp").read_text()
    out = {}
    for trick in sorted(used):
        if trick[3:].replace("_", "") not in known:
            found = re.search(rf"\({trick},.*?\}},\s*\"([^\"]*)\"", text, re.S)
            if found:  # Otherwise Ship has no option for it either, and it is always off.
                out[trick] = found[1]
    return out


def entrances():
    """What Ship can shuffle: each way, the one back, and the numbers the game has for them."""
    include = SOURCE.parents[2] / "include"
    numbers = {name: i for i, name in enumerate(re.findall(
        r"^/\* 0x\w+ \*/ DEFINE_ENTRANCE\((\w+)", (include / "tables/entrance_table.h").read_text(), re.M))}
    grottos = re.findall(r"RANDO_ENUM_ITEM\((GROTTO_\w+_OFFSET)\)", (SOURCE / "randomizerEnums/RandomizerMiscEnums.h").read_text())
    for i, name in enumerate(grottos):
        numbers[f"ENTRANCE_GROTTO_LOAD({name})"], numbers[f"ENTRANCE_GROTTO_EXIT({name})"] = 0x700 + i, 0x800 + i
    text = re.sub(r"//[^\n]*", "", (SOURCE / "entrance.cpp").read_text())
    table = text[text.index("entranceShuffleTable = {"):text.index("auto ctx", text.index("entranceShuffleTable = {"))]
    way = r"\{\s*EntranceType::(\w+),\s*(RR_\w+),\s*(RR_\w+),\s*(\w+(?:\(\w+\))?)\s*\}"
    out, used = [HEADER, "# Kind, the way (from, to, the game's number) and the way back.", "ENTRANCES = ["], set()
    for match in re.finditer(rf"\{{\s*{way},\s*(?:{way}|NO_RETURN_ENTRANCE)\s*\}}", table):
        kind, *there = match.groups()[:4]
        back = match.groups()[5:]
        used.update(there[:2])
        there, back = ((*end[:2], numbers[end[2]]) if end[0] else None for end in (there, back))
        out.append(f'    ("{kind}", {there!r}, {back!r}),')
    assert len(out) - 3 == len(re.findall(r"\{ \{ EntranceType::", table)), len(out)
    out.append("]\n\n# Ship doesn't let a way lead back into the scene it is in.\nSCENES = {")
    for path in [SOURCE / "location_access/root.cpp", *sorted(SOURCE.glob("location_access/*/*.cpp"))]:
        for region, scene in re.findall(r'areaTable\[(RR_\w+)\]\s*=\s*Region\("[^"]*",\s*(\w+)', path.read_text()):
            out.append(f"    {region!r}: {scene!r},")
    (OUT / "entrance_table.py").write_text("\n".join(out) + "\n}\n")


names, bushes = locations()
entrances()
helpers()
rows = regions(names)
rows["KF_SARIAS_HOUSE"] = "Banjo's House"  # Saria's is gone, and his has its two entrances
with (OUT / "table.py").open("a") as table:
    table.write(spirit())
made = (OUT / "table.py").read_text() + (OUT / "helpers.py").read_text()
lines = [HEADER, "REGIONS = {", *(f"    {key!r}: {name!r}," for key, name in rows.items()), "}\n",
         "BUSHES = [", *(f"    {name!r}," for name in bushes.values()), "]\n",
         "TRICKS = {", *(f"    {k!r}: {v!r}," for k, v in tricks(set(re.findall(r"\bRT_\w+", made))).items()), "}"]
(OUT / "names.py").write_text("\n".join(lines) + "\n")
print(len(rows), "regions,", len(names), "locations,", len(bushes), "bushes")

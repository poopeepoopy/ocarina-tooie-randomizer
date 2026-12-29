"""What the rules in table.py and helpers.py are put together from.

An expression is True, False or an Expression, and is made as simple as possible right away,
so what an option decides is gone from it before Archipelago gets it.
"""
from functools import wraps

from rule_builder.rules import And as AndRule, Or as OrRule, Rule


class Expression:
    """kind is "and", "or" or "is"; parts are the expressions, or for "is" the one Archipelago rule."""

    def __init__(self, kind, parts):
        self.kind, self.parts, self.key = kind, parts, (kind, parts)

    def __eq__(self, other):
        return isinstance(other, Expression) and self.key == other.key

    def __hash__(self):
        return hash(self.key)

    def __bool__(self):
        raise TypeError("Only Archipelago can say whether this is true")

    def rule(self, rules) -> Rule:
        if self.kind == "is":
            return rules[self.parts]
        parts = [part.rule(rules) for part in self.parts]
        return AndRule(*parts) if self.kind == "and" else OrRule(*parts)


def _join(kind, neutral, parts):
    flat = {}
    for part in parts:
        if isinstance(part, Pick):
            part = part.value()
        if not isinstance(part, Expression):
            if bool(part) != neutral:
                return not neutral
        elif part.kind == kind:
            flat.update(dict.fromkeys(part.parts))
        else:
            flat[part] = None
    # A or (A and B) is A, and A and (A or B) is too.
    other = "or" if kind == "and" else "and"
    kept = tuple(part for part in flat
                 if part.kind != other or not any(inner in flat for inner in part.parts))
    if not kept:
        return neutral
    return kept[0] if len(kept) == 1 else Expression(kind, kept)


def And(*parts):
    return _join("and", True, parts)


def Or(*parts):
    return _join("or", False, parts)


def Not(part):
    """Only for what an option decides: with more items you never lose a way."""
    return not part


class Pick:
    """One of two values, depending on something the player may not have yet."""

    def __init__(self, condition, yes, no):
        self.condition, self.yes, self.no = condition, yes, no

    def value(self):
        return Or(And(self.condition, self.yes), self.no)


def pick(condition, yes, no):
    return Pick(condition, yes, no) if isinstance(condition, Expression) else yes if condition else no


def shared(function):
    """Works each call out once per age, and a Pick for both of its values."""
    @wraps(function)
    def call(l, *args, **kwargs):
        for i, arg in enumerate(args):
            if isinstance(arg, Pick):
                return Or(And(arg.condition, call(l, *args[:i], arg.yes, *args[i + 1:], **kwargs)),
                          call(l, *args[:i], arg.no, *args[i + 1:], **kwargs))
        key = (function.__name__, l.IsChild, l.IsAdult, args, tuple(kwargs.items()))
        if key not in l.known:
            l.known[key] = function(l, *args, **kwargs)
        return l.known[key]
    return call

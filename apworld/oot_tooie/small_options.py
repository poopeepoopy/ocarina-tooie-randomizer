"""Options of Ship's randomizer that oot_soh doesn't have, and that aren't shuffles."""
from Options import DefaultOnToggle, Range, Toggle


class PondFishCount(Range):
    """
    How many fish of the fishing pond hold an item, if Shuffle Fish includes the pond. With fewer than 15, any fish
    you catch counts as the next one.
    """
    display_name = "Pond Fish Count"
    range_start = 1
    range_end = 15
    default = 15


class PondFishAgeSplit(DefaultOnToggle):
    """
    Whether child and adult Link each have their own pond fish to catch. Without it only one set of them counts, and
    either age can catch it.
    """
    display_name = "Pond Fish Age Split"


class SkipPlantingBeans(Toggle):
    """
    All magic bean plants are there for adult Link as soon as you have the magic beans. With Shuffle Bean Souls,
    each plant still needs its soul.
    """
    display_name = "Skip Planting Beans"


class SkipChildStealth(Toggle):
    """
    Child Link goes straight to Zelda from the crawlspace, past the guards of the castle courtyard.
    """
    display_name = "Skip Child Stealth"


SMALL_OPTIONS = {"pond_fish_count": PondFishCount, "pond_fish_age_split": PondFishAgeSplit,
                 "skip_planting_beans": SkipPlantingBeans, "skip_child_stealth": SkipChildStealth}

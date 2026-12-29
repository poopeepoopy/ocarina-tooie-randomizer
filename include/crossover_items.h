// Which game an item of the seed belongs to, and the model it is shown with in the
// other one. Both games are compiled with this.
#pragma once
#include <cstddef>
#include <cstdint>
#include <iterator>
#include <string_view>

// Items and locations below this are Ocarina's, from here on Tooie's.
inline constexpr int64_t kCrossoverFirstTooieId = 100000;

// Tooie writes these models from the player's ROM into this file; Ocarina reads it.
// All numbers big endian: "XIT1", how many, then for each its number in the ROM, its
// size, and it.
#define CROSSOVER_ITEMS_FILE "banjo-items.bin"

// Tooie's logo, for the title screen of both games (soh/CrossoverTitle.cpp): its dots from the
// top left, each red, green, blue and how solid.
// Tooie's staff: "#", the number of the text, and then its lines
#define CROSSOVER_CREDITS_FILE "banjo-credits.txt"
#define CROSSOVER_LOGO_FILE "banjo-logo.bin"
#define CROSSOVER_LOGO_WIDTH 256
#define CROSSOVER_LOGO_HEIGHT 128
inline constexpr uint32_t kCrossoverItemsMark = 0x58495431;

// How a model of Tooie's looks when it is an item.
struct CrossoverTooieLook {
    uint16_t model;            // in Tooie's ROM
    float size = 40.0f;        // its longest side when it is held up
    uint32_t parts = 0;        // of the parts that can be left out, a bit for each that is there
    uint32_t tint = 0xFFFFFF;  // for what Tooie colors itself
    int8_t limbs[4] = {};      // the joints of arms and legs that are stretched out in the model
    bool shade = false;        // for one that Tooie draws in a single color
    uint32_t recolor = 0;      // if not 0: all of it in shades of this
};
namespace crossover_looks {
inline constexpr uint32_t Part(int k) {
    return 1u << k;
}
inline constexpr CrossoverTooieLook Jinjo(uint32_t color) {
    return { 0x643, 46.0f, 0, color, { 7, 4 }, true };
}
inline constexpr CrossoverTooieLook kJiggy{ 0x610, 44.0f };
inline constexpr CrossoverTooieLook kJamjars{ 0x7D6, 48.0f, Part(3) | Part(5) | Part(6), 0xFFFFFF, { 8, 12 } };
inline constexpr CrossoverTooieLook kMumbo{ 0x665, 52.0f, 0, 0xFFFFFF, { 22, 16 } };
inline constexpr CrossoverTooieLook kJiggywiggy{ 0x83E, 44.0f };
inline constexpr CrossoverTooieLook kGrunty{ 0x901, 52.0f, 0, 0xFFFFFF, { 5, 13 } };
inline constexpr CrossoverTooieLook kBackpack{ 0x61B, 38.0f };
inline constexpr CrossoverTooieLook kTrainSign{ 0x931, 40.0f };
inline constexpr CrossoverTooieLook kLid{ 0x917, 44.0f };
inline constexpr CrossoverTooieLook kPage{ 0x7F3, 40.0f };
inline constexpr CrossoverTooieLook kBlueEgg{ 0x634, 32.0f, 0, 0x3C82FF, {}, true };
inline constexpr CrossoverTooieLook kTurboTrainers{ 0x617, 40.0f };
} // namespace crossover_looks

struct CrossoverTooieItem {
    std::string_view name; // as in the seed
    CrossoverTooieLook look;
};
inline constexpr CrossoverTooieItem kCrossoverTooieItems[] = {
    { "Jiggy", crossover_looks::kJiggy },
    { "Cheato Page", crossover_looks::kPage },
    { "Empty Honeycomb", { 0x612 } },
    { "Health Upgrade", { 0x614 } },
    { "5 Notes", { 0x6EC, 36.0f } },
    { "Treble Clef", { 0x6ED, 42.0f } },
    { "Bass Clef", { 0x6ED, 42.0f } },
    { "Doubloon", { 0x7C0, 32.0f } },
    { "Big Top Ticket", { 0x7BF } },
    { "Green Relic", { 0x913 } },
    { "Bean", { 0x8CF, 34.0f } },
    { "Glowbo", { 0x766 } },
    { "Mumbo Token", { 0x697 } },
    { "Ice Key", { 0x63B, 44.0f } },
    { "Pink Mystery Egg", { 0x63C, 40.0f, crossover_looks::Part(5) } },
    { "Blue Mystery Egg", { 0x63C, 40.0f, crossover_looks::Part(4) } },
    { "Golden Egg Nest", { 0x670, 32.0f } },
    { "Egg Nest", { 0x6EA, 38.0f, crossover_looks::Part(1) } },
    { "Feather Nest", { 0x6EF, 38.0f, crossover_looks::Part(1) } },
    { "Big-O Pants", { 0x8B1, 38.0f } },
    { "Banjo's House Key", { 0x63B, 46.0f, 0, 0xFFFFFF, {}, false, 0xFFE650 } },
    { "Chuffy", { 0x91C, 46.0f } },

    { "White Jinjo", crossover_looks::Jinjo(0xFFFFFF) },
    { "Orange Jinjo", crossover_looks::Jinjo(0xFF8214) },
    { "Yellow Jinjo", crossover_looks::Jinjo(0xFFE61E) },
    { "Brown Jinjo", crossover_looks::Jinjo(0x96592A) },
    { "Green Jinjo", crossover_looks::Jinjo(0x2ED23C) },
    { "Red Jinjo", crossover_looks::Jinjo(0xF02828) },
    { "Blue Jinjo", crossover_looks::Jinjo(0x3264FF) },
    { "Purple Jinjo", crossover_looks::Jinjo(0xAA3CE6) },
    { "Black Jinjo", crossover_looks::Jinjo(0x3C3C3C) },
    { "Jinjo Multiplayer Character (Nothing)", crossover_looks::Jinjo(0xFFFFFF) },

    // What Banjo and Kazooie learn and there is an object for.
    { "Blue Eggs", crossover_looks::kBlueEgg },
    { "Progressive Eggs", crossover_looks::kBlueEgg },
    { "Fire Eggs", { 0x890, 32.0f } },
    { "Grenade Eggs", { 0x677, 34.0f } },
    { "Ice Eggs", { 0x891, 32.0f } },
    { "Clockwork Kazooie Eggs", { 0x60E, 46.0f } },
    { "Claw Clamber Boots", { 0x832, 42.0f } },
    { "Springy Step Shoes", { 0x7AA, 42.0f } },
    { "Stilt Stride", { 0x616, 40.0f } },
    { "Turbo Trainers", crossover_looks::kTurboTrainers },
    { "Progressive Shoes", crossover_looks::kTurboTrainers },
    { "Shack Pack", crossover_looks::kBackpack },
    { "Snooze Pack", crossover_looks::kBackpack },
    { "Sack Pack", crossover_looks::kBackpack },
    { "Taxi Pack", crossover_looks::kBackpack },
    { "Pack Whack", crossover_looks::kBackpack },
    { "Baby T-Rex Roar", { 0x609, 46.0f } },
    { "Cheato Reward: Feathers", { 0x6EF, 38.0f, crossover_looks::Part(1) } },
    { "Cheato Reward: Eggs", { 0x6EA, 38.0f, crossover_looks::Part(1) } },
    { "Cheato Reward: Fallproof", crossover_looks::kPage },
    { "Cheato Reward: Honeyback", { 0x614 } },
    { "Cheato Reward: Jukebox", { 0x6EC, 36.0f } },

    // For the others, who teaches them.
    { "Grip Grab", crossover_looks::kJamjars },
    { "Breegull Blaster", crossover_looks::kJamjars },
    { "Egg Aim", crossover_looks::kJamjars },
    { "Bill Drill", crossover_looks::kJamjars },
    { "Beak Bayonet", crossover_looks::kJamjars },
    { "Airborne Egg Aiming", crossover_looks::kJamjars },
    { "Split Up", crossover_looks::kJamjars },
    { "Wing Whack", crossover_looks::kJamjars },
    { "Talon Torpedo", crossover_looks::kJamjars },
    { "Sub-Aqua Egg Aiming", crossover_looks::kJamjars },
    { "Glide", crossover_looks::kJamjars },
    { "Leg Spring", crossover_looks::kJamjars },
    { "Hatch", crossover_looks::kJamjars },
    { "Fast Swimming", crossover_looks::kJamjars },
    { "Double Air", crossover_looks::kJamjars },
    { "Breegull Bash", crossover_looks::kJamjars },
    { "Homing Eggs Toggle", crossover_looks::kJamjars },
    { "Amaze-O-Gaze", crossover_looks::kJamjars },
    { "Dive", crossover_looks::kJamjars },
    { "Flight Pad", crossover_looks::kJamjars },
    { "Ground Rat-a-tat Rap", crossover_looks::kJamjars },
    { "Roll", crossover_looks::kJamjars },
    { "Air Rat-a-tat Rap", crossover_looks::kJamjars },
    { "Beak Barge", crossover_looks::kJamjars },
    { "Tall Jump", crossover_looks::kJamjars },
    { "Flutter", crossover_looks::kJamjars },
    { "Flap Flip", crossover_looks::kJamjars },
    { "Climb", crossover_looks::kJamjars },
    { "Talon Trot", crossover_looks::kJamjars },
    { "Beak Buster", crossover_looks::kJamjars },
    { "Wonderwing", crossover_looks::kJamjars },
    { "Beak Bomb", crossover_looks::kJamjars },
    { "Third Person Egg Shooting", crossover_looks::kJamjars },
    { "Progressive Beak Buster", crossover_looks::kJamjars },
    { "Progressive Water Training", crossover_looks::kJamjars },
    { "Progressive Bash Attack", crossover_looks::kJamjars },
    { "Progressive Flight", crossover_looks::kJamjars },
    { "Progressive Egg Aim", crossover_looks::kJamjars },
    { "Progressive Adv. Water Training", crossover_looks::kJamjars },
    { "Progressive Adv. Egg Aiming", crossover_looks::kJamjars },

    // Mumbo's magic, and what Humba Wumba turns Banjo into.
    { "Mumbo: Golden Goliath", crossover_looks::kMumbo },
    { "Mumbo: Levitate", crossover_looks::kMumbo },
    { "Mumbo: Power", crossover_looks::kMumbo },
    { "Mumbo: Oxygenate", crossover_looks::kMumbo },
    { "Mumbo: Enlarge", crossover_looks::kMumbo },
    { "Mumbo: EMP", crossover_looks::kMumbo },
    { "Mumbo: Life Force", crossover_looks::kMumbo },
    { "Mumbo: Rain Dance", crossover_looks::kMumbo },
    { "Mumbo: Heal", crossover_looks::kMumbo },
    { "Humba: Stony", { 0x61D, 46.0f, 0, 0xFFFFFF, { 8, 10 } } },
    { "Humba: Detonator", { 0x623, 46.0f } },
    { "Humba: Money Van", { 0x624, 46.0f } },
    { "Humba: Sub", { 0x626, 46.0f } },
    { "Humba: T-Rex", { 0x609, 46.0f } },
    { "Humba: Washing Machine", { 0x60C, 44.0f } },
    { "Humba: Snowball", { 0x60B, 40.0f } },
    { "Humba: Bee", { 0x613, 44.0f } },
    { "Humba: Dragon", { 0x83A, 50.0f, 0, 0xFFFFFF, { 9, 14 } } },

    // Ways to get around.
    { "Mayahem Temple", crossover_looks::kJiggywiggy },
    { "Glitter Gulch Mine", crossover_looks::kJiggywiggy },
    { "Witchyworld", crossover_looks::kJiggywiggy },
    { "Jolly Roger's Lagoon", crossover_looks::kJiggywiggy },
    { "Terrydactyland", crossover_looks::kJiggywiggy },
    { "Grunty Industries", crossover_looks::kJiggywiggy },
    { "Hailfire Peaks", crossover_looks::kJiggywiggy },
    { "Cloud Cuckooland", crossover_looks::kJiggywiggy },
    { "Cauldron Keep", crossover_looks::kJiggywiggy },
    { "* Train Station", crossover_looks::kTrainSign },
    { "* Silo", crossover_looks::kLid },
    { "* Warp Pad", crossover_looks::kLid },

    { "Grunty Warp Spell", crossover_looks::kGrunty },
    { "* Trap", crossover_looks::kGrunty },
};

struct CrossoverOcarinaItem {
    std::string_view name;
    // Its display lists in oot.o2r under objects/, in drawing order. One after a ~ is
    // drawn see-through. #RRGGBB,RRGGBB sets the two colors that the next ones use, and
    // ! stands up one that lies on its back. =RRGGBB after a name replaces its own color.
    // @x,y,z,sx,sy,sz after a name moves and scales it; -z as sx makes its z, turned round, the x.
    const char* lists[8];
};
#include "crossover_ocarina_items.inc"

// Where an item is in one of the tables above, or -1. A name there can begin with a
// star that stands for anything.
template <typename Item, size_t N> constexpr int CrossoverFindItem(const Item (&items)[N], std::string_view name) {
    for (size_t i = 0; i < N; ++i) {
        std::string_view known = items[i].name;
        if (!known.empty() && known.front() == '*') {
            known.remove_prefix(1);
            if (name.size() >= known.size() && name.substr(name.size() - known.size()) == known) {
                return static_cast<int>(i);
            }
        } else if (known == name) {
            return static_cast<int>(i);
        }
    }
    return -1;
}

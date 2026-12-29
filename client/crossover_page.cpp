#include "crossover_page.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <mutex>
#include <sstream>

#include "crossover_client.h"

namespace crossover_page {
const TooieIcon kTooieIcons[] = {
    { "Jiggy", "items/jiggy" },
    { "5 Notes", "items/notes" },
    { "Empty Honeycomb", "items/honey" },
    { "Cheato Page", "items/pages" },
    { "Doubloon", "items/doubloon" },
    { "Big Top Ticket", "items/big_top_ticket" },
    { "Green Relic", "items/green_relic" },
    { "Bean", "items/bean" },
    { "Glowbo", "locations/glowbo" },
    { "Mumbo Token", "items/mumbotoken" },
    { "Health Upgrade", "items/maxhealth" },
    { "Ice Key", "items/ikey" },
    { "Blue Mystery Egg", "items/bmegg" },
    { "Pink Mystery Egg", "items/pmegg" },
    { "Chuffy", "items/chuffy" },

    { "White Jinjo", "items/jinjo_w" },
    { "Orange Jinjo", "items/jinjo_o" },
    { "Yellow Jinjo", "items/jinjo_y" },
    { "Brown Jinjo", "items/jinjo_br" },
    { "Green Jinjo", "items/jinjo_g" },
    { "Red Jinjo", "items/jinjo_r" },
    { "Blue Jinjo", "items/jinjo_bl" },
    { "Purple Jinjo", "items/jinjo_p" },
    { "Black Jinjo", "items/jinjo_bk" },

    { "Dive", "movesmagic/dive" },
    { "Climb", "movesmagic/climb" },
    { "Roll", "movesmagic/roll" },
    { "Tall Jump", "movesmagic/tjump" },
    { "Flutter", "movesmagic/flutter" },
    { "Flap Flip", "movesmagic/fflip" },
    { "Talon Trot", "movesmagic/ttrot" },
    { "Ground Rat-a-tat Rap", "movesmagic/grat" },
    { "Air Rat-a-tat Rap", "movesmagic/arat" },
    { "Beak Barge", "movesmagic/bbarge" },
    { "Beak Buster", "movesmagic/bbust" },
    { "Beak Bomb", "movesmagic/bbomb" },
    { "Flight Pad", "movesmagic/fpad" },
    { "Third Person Egg Shooting", "movesmagic/eggshoot" },
    { "Wonderwing", "movesmagic/wwing" },
    { "Stilt Stride", "movesmagic/sstride" },
    { "Turbo Trainers", "movesmagic/ttrain" },
    { "Grip Grab", "movesmagic/ggrab" },
    { "Breegull Blaster", "movesmagic/bblaster" },
    { "Egg Aim", "movesmagic/eggaim" },
    { "Bill Drill", "movesmagic/bdrill" },
    { "Beak Bayonet", "movesmagic/bbayonet" },
    { "Airborne Egg Aiming", "movesmagic/aireaim" },
    { "Split Up", "movesmagic/splitup" },
    { "Wing Whack", "movesmagic/wwhack" },
    { "Talon Torpedo", "movesmagic/ttorp" },
    { "Sub-Aqua Egg Aiming", "movesmagic/auqaim" },
    { "Springy Step Shoes", "movesmagic/springb" },
    { "Claw Clamber Boots", "movesmagic/clawbts" },
    { "Shack Pack", "movesmagic/shpack" },
    { "Taxi Pack", "movesmagic/taxpack" },
    { "Snooze Pack", "movesmagic/snpack" },
    { "Sack Pack", "movesmagic/sapack" },
    { "Pack Whack", "movesmagic/packwh" },
    { "Hatch", "movesmagic/hatch" },
    { "Leg Spring", "movesmagic/lspring" },
    { "Glide", "movesmagic/glide" },
    { "Fast Swimming", "movesmagic/fswim" },
    { "Double Air", "movesmagic/dair" },
    { "Amaze-O-Gaze", "movesmagic/amazeogaze" },
    { "Breegull Bash", "movesmagic/bbash" },
    { "Baby T-Rex Roar", "movesmagic/roar" },
    { "Blue Eggs", "movesmagic/begg" },
    { "Fire Eggs", "movesmagic/feggs" },
    { "Grenade Eggs", "movesmagic/geggs" },
    { "Ice Eggs", "movesmagic/ieggs" },
    { "Clockwork Kazooie Eggs", "movesmagic/ceggs" },
    { "Homing Eggs Toggle", "movesmagic/homingeggs" },
    { "Cheato Reward: Feathers", "movesmagic/cheatfeather" },
    { "Cheato Reward: Eggs", "movesmagic/cheategg" },
    { "Cheato Reward: Fallproof", "movesmagic/cheatfall" },
    { "Cheato Reward: Honeyback", "movesmagic/cheathoney" },
    { "Cheato Reward: Jukebox", "movesmagic/cheatjuke" },

    { "Mumbo: Golden Goliath", "movesmagic/mumbomt" },
    { "Mumbo: Levitate", "movesmagic/mumbogm" },
    { "Mumbo: Power", "movesmagic/mumboww" },
    { "Mumbo: Oxygenate", "movesmagic/mumbojr" },
    { "Mumbo: Enlarge", "movesmagic/mumbotd" },
    { "Mumbo: EMP", "movesmagic/mumbogi" },
    { "Mumbo: Life Force", "movesmagic/mumbohp" },
    { "Mumbo: Rain Dance", "movesmagic/mumbocc" },
    { "Mumbo: Heal", "movesmagic/mumboih" },
    { "Humba: Stony", "movesmagic/humbamt" },
    { "Humba: Detonator", "movesmagic/humbagm" },
    { "Humba: Money Van", "movesmagic/humbaww" },
    { "Humba: Sub", "movesmagic/humbajr" },
    { "Humba: T-Rex", "movesmagic/humbatd" },
    { "Humba: Washing Machine", "movesmagic/humbagi" },
    { "Humba: Snowball", "movesmagic/humbahp" },
    { "Humba: Bee", "movesmagic/humbacc" },
    { "Humba: Dragon", "movesmagic/humbaih" },

    { "Mayahem Temple", "access/mta" },
    { "Glitter Gulch Mine", "access/gga" },
    { "Witchyworld", "access/wwa" },
    { "Jolly Roger's Lagoon", "access/jra" },
    { "Terrydactyland", "access/tda" },
    { "Grunty Industries", "access/gia" },
    { "Hailfire Peaks", "access/hfa" },
    { "Cloud Cuckooland", "access/cca" },
    { "Cauldron Keep", "access/cka" },

    // One look for all of a kind; the page says which it is.
    { "IoH: Train Station", "locations/tswitch" },
    { "IoH: Plateau Silo", "locations/silo" },
    { "MT: World Entry and Exit Warp Pad", "locations/warp" },
};
const int kTooieIconCount = static_cast<int>(std::size(kTooieIcons));

namespace {
constexpr uint32_t kMark = 0x31414750; // "PGA1"

// ---------------------------------------------------------------------------
// What is on it.

// Something of Link's. The first name is what his own game calls it here; the others are
// items of the seed that are the same thing.
struct Thing {
    std::vector<const char*> names;
    std::vector<const char*> icons; // for one of them, for two...
    bool count = false;             // how many, if more than one
    uint32_t tint = 0xFFFFFF;
};
const std::vector<Thing>& Quest() {
    static const std::vector<Thing> things = {
        { { "Kokiri's Emerald" }, { "gQuestIconKokiriEmeraldTex" } },
        { { "Goron's Ruby" }, { "gQuestIconGoronRubyTex" } },
        { { "Zora's Sapphire" }, { "gQuestIconZoraSapphireTex" } },
        { { "Light Medallion" }, { "gQuestIconMedallionLightTex" } },
        { { "Forest Medallion" }, { "gQuestIconMedallionForestTex" } },
        { { "Fire Medallion" }, { "gQuestIconMedallionFireTex" } },
        { { "Water Medallion" }, { "gQuestIconMedallionWaterTex" } },
        { { "Spirit Medallion" }, { "gQuestIconMedallionSpiritTex" } },
        { { "Shadow Medallion" }, { "gQuestIconMedallionShadowTex" } },
    };
    return things;
}
const std::vector<Thing>& Items() {
    static const std::vector<Thing> things = {
        { { "Deku Stick", "Deku Stick Bag", "Progressive Stick Capacity", "Deku Stick (1)" }, { "gItemIconDekuStickTex" } },
        { { "Deku Nut", "Deku Nut Bag", "Progressive Nut Capacity", "Deku Nuts (5)", "Deku Nuts (10)" }, { "gItemIconDekuNutTex" } },
        { { "Progressive Bomb Bag" }, { "gItemIconBombTex" } },
        { { "Progressive Bow" }, { "gItemIconBowTex" } },
        { { "Fire Arrows" }, { "gItemIconArrowFireTex" } },
        { { "Ice Arrows" }, { "gItemIconArrowIceTex" } },
        { { "Light Arrows" }, { "gItemIconArrowLightTex" } },
        { { "Progressive Slingshot" }, { "gItemIconSlingshotTex" } },
        { { "Boomerang" }, { "gItemIconBoomerangTex" } },
        { { "Progressive Ocarina" }, { "gItemIconOcarinaFairyTex", "gItemIconOcarinaOfTimeTex" } },
        { { "Progressive Bombchu", "Bombchu Bag", "Bombchus (5)", "Bombchus (10)", "Bombchus (20)" }, { "gItemIconBombchuTex" } },
        { { "Progressive Hookshot" }, { "gItemIconHookshotTex", "gItemIconLongshotTex" } },
        { { "Lens of Truth" }, { "gItemIconLensOfTruthTex" } },
        { { "Megaton Hammer" }, { "gItemIconHammerTex" } },
        { { "Magic Bean", "Magic Bean Pack" }, { "gItemIconMagicBeanTex" } },
        { { "Din's Fire" }, { "gItemIconDinsFireTex" } },
        { { "Farore's Wind" }, { "gItemIconFaroresWindTex" } },
        { { "Nayru's Love" }, { "gItemIconNayrusLoveTex" } },
        { { "Kokiri Sword" }, { "gItemIconSwordKokiriTex" } },
        { { "Master Sword" }, { "gItemIconSwordMasterTex" } },
        { { "Biggoron's Sword", "Giant's Knife", "Progressive Goron Sword" }, { "gItemIconSwordBiggoronTex" } },
        { { "Deku Shield" }, { "gItemIconShieldDekuTex" } },
        { { "Hylian Shield" }, { "gItemIconShieldHylianTex" } },
        { { "Mirror Shield" }, { "gItemIconShieldMirrorTex" } },
        { { "Goron Tunic" }, { "gItemIconTunicGoronTex" } },
        { { "Zora Tunic" }, { "gItemIconTunicZoraTex" } },
        { { "Iron Boots" }, { "gItemIconBootsIronTex" } },
        { { "Hover Boots" }, { "gItemIconBootsHoverTex" } },
        { { "Strength Upgrade" },
          { "gItemIconGoronsBraceletTex", "gItemIconSilverGauntletsTex", "gItemIconGoldenGauntletsTex" } },
        { { "Progressive Scale" }, { "gItemIconScaleSilverTex", "gItemIconScaleGoldenTex" } },
        { { "Progressive Wallet" }, { "gItemIconAdultsWalletTex", "gItemIconGiantsWalletTex" } },
        { { "Progressive Magic Meter", "Magic Single", "Magic Double" },
          { "gQuestIconMagicJarSmallTex", "gQuestIconMagicJarBigTex" } },
        { { "Empty Bottle", "Bottle with Milk", "Bottle with Red Potion", "Bottle with Green Potion",
            "Bottle with Blue Potion", "Bottle with Fairy", "Bottle with Fish", "Bottle with Blue Fire", "Bottle with Bugs",
            "Bottle with Poe", "Bottle with Ruto's Letter", "Bottle with Big Poe" },
          { "gItemIconBottleEmptyTex" },
          true },
        { { "Stone of Agony" }, { "gQuestIconStoneOfAgonyTex" } },
        { { "Gerudo Membership Card" }, { "gQuestIconGerudosCardTex" } },
        { { "Gold Skulltula Token" }, { "gQuestIconGoldSkulltulaTex" }, true },
        { { "Double Defense" }, { "gQuestIconHeartContainerTex" } },
        { { "Skeleton Key" }, { "gQuestIconSmallKeyTex" } },
        { { "Fishing Pole" }, { "gItemIconFishingPoleTex" } },
        { { "Roc's Feather" }, { "gRocsFeatherTex" } },
        { { "Greg the Green Rupee" }, { "gRupeeCounterIconTex" }, false, 0xC8FF64 },
        { { "Triforce Piece" }, { "gTriforcePiece" }, true },
        // what is traded
        { { "Weird Egg" }, { "gItemIconWeirdEggTex" } },
        { { "Zelda's Letter" }, { "gItemIconZeldasLetterTex" } },
        { { "Keaton Mask" }, { "gItemIconMaskKeatonTex" } },
        { { "Skull Mask" }, { "gItemIconMaskSkullTex" } },
        { { "Spooky Mask" }, { "gItemIconMaskSpookyTex" } },
        { { "Bunny Hood" }, { "gItemIconMaskBunnyHoodTex" } },
        { { "Mask of Truth" }, { "gItemIconMaskTruthTex" } },
        { { "Pocket Egg" }, { "gItemIconPocketEggTex" } },
        { { "Cojiro" }, { "gItemIconCojiroTex" } },
        { { "Odd Mushroom" }, { "gItemIconOddMushroomTex" } },
        { { "Odd Potion" }, { "gItemIconOddPotionTex" } },
        { { "Poacher's Saw" }, { "gItemIconPoachersSawTex" } },
        { { "Broken Goron's Sword" }, { "gItemIconBrokenGoronsSwordTex" } },
        { { "Prescription" }, { "gItemIconPrescriptionTex" } },
        { { "Eyeball Frog" }, { "gItemIconEyeballFrogTex" } },
        { { "World's Finest Eyedrops" }, { "gItemIconEyeDropsTex" } },
        { { "Claim Check" }, { "gItemIconClaimCheckTex" } },
    };
    return things;
}

struct Song {
    const char *name, *shown;
    uint32_t color;
};
constexpr Song kSongs[] = {
    { "Zelda's Lullaby", "Zelda", 0xFFFFFF },     { "Epona's Song", "Epona", 0xFFFFFF },
    { "Saria's Song", "Saria", 0xFFFFFF },        { "Sun's Song", "Sun", 0xFFFFFF },
    { "Song of Time", "Time", 0xFFFFFF },         { "Song of Storms", "Storms", 0xFFFFFF },
    { "Minuet of Forest", "Forest", 0x96FF64 },   { "Bolero of Fire", "Fire", 0xFF5028 },
    { "Serenade of Water", "Water", 0x6496FF },   { "Requiem of Spirit", "Spirit", 0xFFA000 },
    { "Nocturne of Shadow", "Shadow", 0xFF64FF }, { "Prelude of Light", "Light", 0xFFF064 },
    { "Banjo's Song", "Banjo", 0xFFDC6E },
};

struct Dungeon {
    const char *name, *shown;
    bool small_keys, boss_key, map;
};
constexpr Dungeon kDungeons[] = {
    { "Great Deku Tree", "Deku Tree", false, false, true },
    { "Dodongo's Cavern", "Dodongo", false, false, true },
    { "Jabu-Jabu's Belly", "Jabu-Jabu", false, false, true },
    { "Ice Cavern", "Ice Cavern", false, false, true },
    { "Forest Temple", "Forest", true, true, true },
    { "Fire Temple", "Fire", true, true, true },
    { "Water Temple", "Water", true, true, true },
    { "Shadow Temple", "Shadow", true, true, true },
    { "Spirit Temple", "Spirit", true, true, true },
    { "Bottom of the Well", "Well", true, false, true },
    { "Training Ground", "Training", true, false, false },
    { "Gerudo Fortress", "Fortress", true, false, false },
    { "Ganon's Castle", "Ganon", true, true, false },
    { "Treasure Game", "Chest Game", true, false, false },
};

struct Entry {
    const char *name, *shown;
};
constexpr Entry kButtons[] = {
    { "Ocarina A Button", "A" },         { "Ocarina C Up Button", "Up" },       { "Ocarina C Down Button", "Down" },
    { "Ocarina C Left Button", "Left" }, { "Ocarina C Right Button", "Right" },
};
constexpr Entry kBossSouls[] = {
    { "Gohma's Soul", "Gohma" },         { "King Dodongo's Soul", "King Dodongo" }, { "Barinade's Soul", "Barinade" },
    { "Phantom Ganon's Soul", "Phantom Ganon" }, { "Volvagia's Soul", "Volvagia" }, { "Morpha's Soul", "Morpha" },
    { "Bongo Bongo's Soul", "Bongo Bongo" },     { "Twinrova's Soul", "Twinrova" }, { "Ganon's Soul", "Ganon" },
};
constexpr Entry kDoorKeys[] = {
    { "Guard House Key", "Guard House" },
    { "Market Bazaar Key", "Market Bazaar" },
    { "Market Potion Shop Key", "Market Potions" },
    { "Mask Shop Key", "Mask Shop" },
    { "Market Shooting Gallery Key", "Market Shooting" },
    { "Bombchu Bowling Alley Key", "Bombchu Bowling" },
    { "Treasure Chest Game Building Key", "Chest Game" },
    { "Bombchu Shop Key", "Bombchu Shop" },
    { "Richard's House Key", "Richard's House" },
    { "Alley House Key", "Alley House" },
    { "Back Tower Key", "Back Tower" },
    { "Kakariko Bazaar Key", "Kakariko Bazaar" },
    { "Kakariko Potion Shop Key", "Kakariko Potions" },
    { "Boss's House Key", "Boss's House" },
    { "Granny's Potion Shop Key", "Granny's Shop" },
    { "Skulltula House Key", "Skulltula House" },
    { "Impa's House Key", "Impa's House" },
    { "Windmill Key", "Windmill" },
    { "Kakariko Shooting Gallery Key", "Kakariko Shooting" },
    { "Dampe's Hut Key", "Dampe's Hut" },
    { "Talon's House Key", "Talon's House" },
    { "Stables Key", "Stables" },
    { "Hylia Laboratory Key", "Laboratory" },
    { "Fishing Hole Key", "Fishing Hole" },
};
constexpr Entry kBeanSouls[] = {
    { "Kokiri Forest Bean Soul", "Kokiri Forest" },
    { "Lost Woods Bridge Bean Soul", "Woods Bridge" },
    { "Lost Woods Bean Soul", "Lost Woods" },
    { "Death Mountain Trail Bean Soul", "Mountain Trail" },
    { "Death Mountain Crater Bean Soul", "Mountain Crater" },
    { "Zora's River Bean Soul", "Zora's River" },
    { "Graveyard Bean Soul", "Graveyard" },
    { "Lake Hylia Bean Soul", "Lake Hylia" },
    { "Gerudo Valley Bean Soul", "Gerudo Valley" },
    { "Desert Colossus Bean Soul", "Desert Colossus" },
};
// Banjo has a Climb too, so these are called Link's.
constexpr Entry kAbilities[] = {
    { "Link: Swim", "Swim" },
    { "Link: Climb", "Climb" },
    { "Link: Crawl", "Crawl" },
    { "Link: Grab", "Grab" },
    { "Link: Open Chests", "Open Chests" },
    { "Link: Speak Kokiri", "Speak Kokiri" },
    { "Link: Speak Hylian", "Speak Hylian" },
    { "Link: Speak Goron", "Speak Goron" },
    { "Link: Speak Zora", "Speak Zora" },
    { "Link: Speak Gerudo", "Speak Gerudo" },
    { "Link: Speak Deku", "Speak Deku" },
};

constexpr const char* kJinjos[] = { "White Jinjo", "Orange Jinjo", "Yellow Jinjo", "Brown Jinjo", "Green Jinjo",
                                    "Red Jinjo",   "Blue Jinjo",   "Purple Jinjo", "Black Jinjo" };

struct Move {
    const char* name;
    const char* shown = nullptr; // if shorter
};
constexpr Move kMoves[] = {
    // those Banjo had learned before
    { "Dive" }, { "Climb" }, { "Roll" }, { "Tall Jump" }, { "Flutter" }, { "Flap Flip" }, { "Talon Trot" },
    { "Ground Rat-a-tat Rap", "Ground Rap" }, { "Air Rat-a-tat Rap", "Air Rap" }, { "Beak Barge" }, { "Beak Buster" },
    { "Beak Bomb" }, { "Flight Pad" }, { "Third Person Egg Shooting", "Egg Shooting" }, { "Wonderwing" },
    { "Stilt Stride" }, { "Turbo Trainers" },
    // and Jamjars' and the others'
    { "Grip Grab" }, { "Breegull Blaster" }, { "Egg Aim" }, { "Bill Drill" }, { "Beak Bayonet" },
    { "Airborne Egg Aiming", "Airborne Egg Aim" }, { "Split Up" }, { "Wing Whack" }, { "Talon Torpedo" },
    { "Sub-Aqua Egg Aiming", "Sub-Aqua Egg Aim" }, { "Springy Step Shoes" }, { "Claw Clamber Boots" }, { "Shack Pack" },
    { "Taxi Pack" }, { "Snooze Pack" }, { "Sack Pack" }, { "Pack Whack" }, { "Hatch" }, { "Leg Spring" }, { "Glide" },
    { "Fast Swimming" }, { "Double Air" }, { "Amaze-O-Gaze" }, { "Breegull Bash" }, { "Blue Eggs" }, { "Fire Eggs" },
    { "Grenade Eggs" }, { "Ice Eggs" }, { "Clockwork Kazooie Eggs", "Clockwork Eggs" }, { "Homing Eggs Toggle", "Homing Eggs" },
    { "Baby T-Rex Roar", "T-Rex Roar" },
    { "Cheato Reward: Feathers", "Double Feathers" }, { "Cheato Reward: Eggs", "Double Eggs" },
    { "Cheato Reward: Fallproof", "Fallproof" }, { "Cheato Reward: Honeyback", "Honeyback" },
    { "Cheato Reward: Jukebox", "Jukebox" },
};

struct World {
    const char *name, *shown, *mumbo, *humba;
    std::array<Entry, 2> stations;
    std::array<Entry, 7> ways; // its warp pads, or silos
};
constexpr World kWorlds[] = {
    { "Mayahem Temple",
      "Mayahem",
      "Golden Goliath",
      "Stony",
      {},
      { { { "MT: World Entry and Exit Warp Pad", "Entrance" },
          { "MT: Outside Mumbo's Skull Warp Pad", "Mumbo" },
          { "MT: Prison Compound Warp Pad", "Prison" },
          { "MT: Near Wumba's Wigwam Warp Pad", "Humba" },
          { "MT: Kickball Stadium Lobby Warp Pad", "Kickball" } } } },
    { "Glitter Gulch Mine",
      "Glitter Gulch",
      "Levitate",
      "Detonator",
      {},
      { { { "GGM: World Entry and Exit Warp Pad", "Entrance" },
          { "GGM: Outside Mumbo's Skull Warp Pad", "Mumbo" },
          { "GGM: Inside Wumba's Wigwam Warp Pad", "Humba" },
          { "GGM: Outside the Crushing Shed Warp Pad", "Crusher" },
          { "GGM: Near the Train Station Warp Pad", "Station" } } } },
    { "Witchyworld",
      "Witchyworld",
      "Power",
      "Money Van",
      { { { "WW: Train Station", "Station" } } },
      { { { "WW: World Entry and Exit Warp Pad", "Entrance" },
          { "WW: Behind the Big Top Tent Warp Pad", "Big Top" },
          { "WW: Space Zone Warp Pad", "Space" },
          { "WW: Outside Wumba's Wigwam Warp Pad", "Humba" },
          { "WW: Outside Mumbo's Skull Warp Pad", "Mumbo" } } } },
    { "Jolly Roger's Lagoon",
      "Jolly Roger",
      "Oxygenate",
      "Sub",
      {},
      { { { "JRL: Town Center Warp Pad", "Town" },
          { "JRL: Atlantis Warp Pad", "Atlantis" },
          { "JRL: Sunken Ship Warp Pad", "Ship" },
          { "JRL: Big Fish Cavern Warp Pad", "Big Fish" },
          { "JRL: Lockers Cavern Warp Pad", "Lockers" } } } },
    { "Terrydactyland",
      "Terrydactyl",
      "Enlarge",
      "T-Rex",
      { { { "TDL: Train Station", "Station" } } },
      { { { "TDL: World Entry and Exit Warp Pad", "Entrance" },
          { "TDL: Stomping Plains Warp Pad", "Stomping" },
          { "TDL: Outside Mumbo's Skull Warp Pad", "Mumbo" },
          { "TDL: Outside Wumba's Wigwam Warp Pad", "Humba" },
          { "TDL: Top of the Mountain Warp Pad", "Top" } } } },
    { "Grunty Industries",
      "Industries",
      "EMP",
      "Washing Machine",
      { { { "GI: Train Station", "Station" } } },
      { { { "GI Floor 1: Entrance Door Warp Pad", "Floor 1" },
          { "GI Floor 2: Outside Wumba's Wigwam Warp Pad", "Floor 2" },
          { "GI Floor 3: Outside Mumbo's Skull Warp Pad", "Floor 3" },
          { "GI Floor 4: Near the Crushers Warp Pad", "Floor 4" },
          { "GI Outside: On the Roof Outside Warp Pad", "Roof" } } } },
    { "Hailfire Peaks",
      "Hailfire",
      "Life Force",
      "Snowball",
      { { { "HFP: Lava Side Train Station", "Lava" }, { "HFP: Icy Side Train Station", "Icy" } } },
      { { { "HFP: Fire Side - Lower Area (Mumbo) Warp Pad", "Fire Low" },
          { "HFP: Fire Side - Upper Area Warp Pad", "Fire High" },
          { "HFP: Ice Side - Upper Area Warp Pad", "Ice High" },
          { "HFP: Ice Side - Lower Area (Wumba) Warp Pad", "Ice Low" },
          { "HFP: Ice Side - Inside Icicle Grotto Warp Pad", "Grotto" } } } },
    { "Cloud Cuckooland",
      "Cuckooland",
      "Rain Dance",
      "Bee",
      {},
      { { { "CCL: World Entry and Exit Warp Pad", "Entrance" }, { "CCL: Central Cavern Warp Pad", "Cavern" } } } },
    { "Cauldron Keep",
      "Cauldron Keep",
      nullptr,
      nullptr,
      {},
      { { { "CK: Bottom of the Tower Warp Pad", "Bottom" }, { "CK: Top of the Tower Warp Pad", "Top" } } } },
    { nullptr,
      "Isle o' Hags",
      "Heal",
      "Dragon",
      { { { "IoH: Train Station", "Station" } } },
      { { { "IoH: Jinjo Village Silo", "Village" },
          { "IoH: Wooded Hollow Silo", "Hollow" },
          { "IoH: Plateau Silo", "Plateau" },
          { "IoH: Pine Grove Silo", "Grove" },
          { "IoH: Cliff Top Silo", "Cliff Top" },
          { "IoH: Wasteland Silo", "Wasteland" },
          { "IoH: Quagmire Silo", "Quagmire" } } } },
};

// Each one received gives the next of these.
struct Progressive {
    const char* name;
    std::array<const char*, 5> gives;
};
constexpr Progressive kProgressive[] = {
    { "Progressive Beak Buster", { "Beak Buster", "Bill Drill" } },
    { "Progressive Eggs", { "Fire Eggs", "Grenade Eggs", "Ice Eggs", "Clockwork Kazooie Eggs" } },
    { "Progressive Shoes", { "Stilt Stride", "Turbo Trainers", "Springy Step Shoes", "Claw Clamber Boots" } },
    { "Progressive Water Training", { "Dive", "Double Air", "Fast Swimming" } },
    { "Progressive Bash Attack", { "Ground Rat-a-tat Rap", "Breegull Bash" } },
    { "Progressive Flight", { "Flight Pad", "Beak Bomb", "Airborne Egg Aiming" } },
    { "Progressive Egg Aim", { "Third Person Egg Shooting", "Egg Aim" } },
    { "Progressive Adv. Water Training",
      { "Dive", "Sub-Aqua Egg Aiming", "Talon Torpedo", "Double Air", "Fast Swimming" } },
    { "Progressive Adv. Egg Aiming", { "Third Person Egg Shooting", "Amaze-O-Gaze", "Egg Aim", "Breegull Blaster" } },
};

// ---------------------------------------------------------------------------
// What there is.
std::mutex sMutex;
Counts sReceived, sOwn;

int Get(const Counts& counts, const std::string& name) {
    const auto found = counts.find(name);
    return found == counts.end() ? 0 : found->second;
}

Counts Expanded(const Counts& received) {
    Counts out = received;
    for (const Progressive& p : kProgressive) {
        int left = Get(received, p.name);
        for (const char* name : p.gives) {
            if (name != nullptr && left-- > 0) {
                out[name] = std::max(out[name], 1);
            }
        }
    }
    out["Notes"] = 5 * Get(received, "5 Notes") + 10 * Get(received, "Bass Clef") + 20 * Get(received, "Treble Clef");
    for (const auto* things : { &Quest(), &Items() }) {
        for (const Thing& thing : *things) {
            int sum = 0;
            for (const char* name : thing.names) {
                sum += Get(received, name);
            }
            out[thing.names[0]] = sum;
        }
    }
    return out;
}

// ---------------------------------------------------------------------------
// The pictures.
Pictures sPictures;

template <typename T> void Put(std::ostream& file, T value) {
    file.write(reinterpret_cast<const char*>(&value), sizeof(value));
}
uint32_t Take(std::istream& file) {
    uint32_t value = 0;
    file.read(reinterpret_cast<char*>(&value), sizeof(value));
    return value;
}

bool HavePictures() {
    if (!sPictures.empty()) {
        return true;
    }
    std::ifstream file(CROSSOVER_PAGE_FILE, std::ios::binary);
    if (!file || Take(file) != kMark) {
        return false;
    }
    Pictures read;
    for (uint32_t left = Take(file); left > 0 && file; --left) {
        const uint32_t length = Take(file);
        if (!file || length > 200) {
            return false;
        }
        std::string name(length, 0);
        file.read(name.data(), length);
        Picture picture;
        picture.width = static_cast<int>(Take(file));
        picture.height = static_cast<int>(Take(file));
        if (!file || picture.width < 1 || picture.width > 1024 || picture.height < 1 || picture.height > 1024) {
            return false;
        }
        picture.dots.resize(static_cast<size_t>(picture.width) * picture.height * 4);
        file.read(reinterpret_cast<char*>(picture.dots.data()), static_cast<std::streamsize>(picture.dots.size()));
        read.emplace(std::move(name), std::move(picture));
    }
    if (!file) {
        return false;
    }
    sPictures = std::move(read);
    return true;
}

// ---------------------------------------------------------------------------
// Drawing.
struct Color {
    float r, g, b;
};
constexpr Color FromHex(uint32_t c) {
    return { static_cast<float>((c >> 16) & 255), static_cast<float>((c >> 8) & 255), static_cast<float>(c & 255) };
}
constexpr Color kWhite = FromHex(0xFFFFFF), kGold = FromHex(0xFFDC6E), kMissing = FromHex(0x6E7488), kDark = FromHex(0x000000);

class Canvas {
  public:
    Canvas(int width, int height) {
        mOut.width = width;
        mOut.height = height;
        mOut.dots.resize(static_cast<size_t>(width) * height * 4);
    }

    void Panel(float x, float y, float w, float h, float round, Color top, Color bottom, float solid) {
        ForEach(x, y, w, h, [&](int px, int py, float cx, float cy) {
            const float dx = std::max({ x + round - cx, cx - (x + w - round), 0.0f });
            const float dy = std::max({ y + round - cy, cy - (y + h - round), 0.0f });
            const float edge = std::clamp(round - std::hypot(dx, dy) + 0.5f, 0.0f, 1.0f), down = (cy - y) / h;
            Blend(px, py,
                  { top.r + (bottom.r - top.r) * down, top.g + (bottom.g - top.g) * down, top.b + (bottom.b - top.b) * down },
                  edge * solid);
        });
    }

    // An icon inside a square. Dim and without its colors if it is missing.
    void Icon(const std::string& name, float x, float y, float size, bool have, Color tint = kWhite) {
        const auto found = sPictures.find(name);
        if (found == sPictures.end()) {
            return;
        }
        const Picture& from = found->second;
        const float scale = static_cast<float>(std::max(from.width, from.height)) / size;
        x += (size - static_cast<float>(from.width) / scale) / 2;
        y += (size - static_cast<float>(from.height) / scale) / 2;
        ForEach(x, y, static_cast<float>(from.width) / scale, static_cast<float>(from.height) / scale,
                [&](int px, int py, float cx, float cy) {
                    const auto dot = Sample(from, (cx - x) * scale, (cy - y) * scale);
                    const Color color = { dot[0] * tint.r / 255, dot[1] * tint.g / 255, dot[2] * tint.b / 255 };
                    if (have) {
                        Blend(px, py, color, dot[3]);
                    } else {
                        const float light = (color.r * 0.3f + color.g * 0.59f + color.b * 0.11f) * 0.42f;
                        Blend(px, py, { light, light, light * 1.1f }, dot[3] * 0.72f);
                    }
                });
    }

    // Points up, down, left, or right.
    void Arrow(float x, float y, float size, char way, Color color, float solid) {
        ForEach(x, y, size, size, [&](int px, int py, float cx, float cy) {
            float along = (cy - y) / size, across = (cx - x) / size - 0.5f;
            if (way == 'L' || way == 'R') {
                along = (cx - x) / size;
                across = (cy - y) / size - 0.5f;
            }
            if (way == 'D' || way == 'R') {
                along = 1 - along;
            }
            Blend(px, py, color, std::clamp((along * 0.5f - std::abs(across)) * size + 0.5f, 0.0f, 1.0f) * solid);
        });
    }

    float Width(const std::string& text, float size) const {
        float width = 0;
        for (const char c : text) {
            width += Advance(c, size);
        }
        return width;
    }
    // at: 0 from the left, 0.5 around x, 1 up to it. Narrower letters if it is wider than most.
    void Text(const std::string& text, float x, float y, float size, Color color, float at = 0, float most = 0) {
        const float width = Width(text, size), narrow = most > 0 && width > most ? most / width : 1.0f;
        x -= width * narrow * at;
        for (const char c : text) {
            const auto found = sPictures.find(std::string(1, c));
            if (c != ' ' && found != sPictures.end()) {
                Letter(found->second, x + size / 14, y + size / 14, size, narrow, kDark);
                Letter(found->second, x, y, size, narrow, color);
            }
            x += Advance(c, size) * narrow;
        }
    }

    Picture Done() {
        return std::move(mOut);
    }

  private:
    float Advance(char c, float size) const {
        const auto found = sPictures.find(std::string(1, c));
        if (c == ' ' || found == sPictures.end()) {
            return size * 0.3f;
        }
        const Picture& from = found->second;
        return (static_cast<float>(from.width) + 1.0f) * size / static_cast<float>(from.height);
    }
    void Letter(const Picture& from, float x, float y, float size, float narrow, Color color) {
        const float scale = static_cast<float>(from.height) / size;
        ForEach(x - 1, y, static_cast<float>(from.width) / scale * narrow + 2, size, [&](int px, int py, float cx, float cy) {
            Blend(px, py, color, std::min(1.0f, 1.25f * Sample(from, (cx - x) * scale / narrow, (cy - y) * scale)[3]));
        });
    }
    template <typename F> void ForEach(float x, float y, float w, float h, F&& f) {
        const int x1 = std::min(mOut.width, static_cast<int>(std::ceil(x + w)));
        const int y1 = std::min(mOut.height, static_cast<int>(std::ceil(y + h)));
        for (int py = std::max(0, static_cast<int>(std::floor(y))); py < y1; ++py) {
            for (int px = std::max(0, static_cast<int>(std::floor(x))); px < x1; ++px) {
                f(px, py, static_cast<float>(px) + 0.5f, static_cast<float>(py) + 0.5f);
            }
        }
    }
    // Between the four dots around it; nothing outside. The last one from 0 to 1.
    static std::array<float, 4> Sample(const Picture& from, float x, float y) {
        x -= 0.5f;
        y -= 0.5f;
        const int x0 = static_cast<int>(std::floor(x)), y0 = static_cast<int>(std::floor(y));
        std::array<float, 4> sum{};
        for (int k = 0; k < 4; ++k) {
            const int px = x0 + (k & 1), py = y0 + (k >> 1);
            if (px < 0 || py < 0 || px >= from.width || py >= from.height) {
                continue;
            }
            const uint8_t* const dot = &from.dots[(static_cast<size_t>(py) * from.width + px) * 4];
            const float part = (1 - std::abs(x - static_cast<float>(px))) * (1 - std::abs(y - static_cast<float>(py)));
            const float solid = part * dot[3] / 255.0f;
            for (int c = 0; c < 3; ++c) {
                sum[c] += dot[c] * solid;
            }
            sum[3] += solid;
        }
        for (int c = 0; c < 3 && sum[3] > 0; ++c) {
            sum[c] /= sum[3];
        }
        return sum;
    }
    void Blend(int x, int y, Color color, float solid) {
        if (solid <= 0) {
            return;
        }
        uint8_t* const dot = &mOut.dots[(static_cast<size_t>(y) * mOut.width + x) * 4];
        const float under = dot[3] / 255.0f * (1 - solid), sum = solid + under;
        const float c[3] = { color.r, color.g, color.b };
        for (int k = 0; k < 3; ++k) {
            dot[k] = static_cast<uint8_t>(std::lround(std::clamp((c[k] * solid + dot[k] * under) / sum, 0.0f, 255.0f)));
        }
        dot[3] = static_cast<uint8_t>(std::lround(std::min(sum, 1.0f) * 255));
    }
    Picture mOut;
};

// An icon with its name beside it.
void DrawEntry(Canvas& canvas, const std::string& icon, const char* shown, float x, float y, float size, float width,
               bool have, Color tint = kWhite) {
    canvas.Icon(icon, x, y, size, have, tint);
    const float letters = std::min(size * 0.72f, 23.0f);
    canvas.Text(shown, x + size + 5, y + (size - letters) / 2 + 1, letters, have ? kWhite : kMissing, 0, width - size - 9);
}

void DrawThings(Canvas& canvas, const Counts& have, const std::vector<Thing>& things, float x, float y, float cell,
                size_t in_row) {
    const float icon = cell - 8;
    for (size_t i = 0; i < things.size(); ++i) {
        const Thing& thing = things[i];
        const int count = Get(have, thing.names[0]);
        const float cx = x + cell * static_cast<float>(i % in_row) + 4, cy = y + cell * static_cast<float>(i / in_row);
        canvas.Icon(thing.icons[std::clamp(count, 1, static_cast<int>(thing.icons.size())) - 1], cx, cy, icon, count > 0,
                    FromHex(thing.tint));
        if (thing.count && count > 0) {
            canvas.Text(std::to_string(count), cx + icon + 4, cy + icon - 22, 24, kWhite, 1);
        }
    }
}

constexpr float kLeft = 40, kWide = 1200;

void DrawDungeons(Canvas& canvas, const Counts& have, float x, float top) {
    constexpr float kRow = 31, kColumn = 340;
    for (size_t side = 0; side < 2; ++side) {
        const float cx = x + kColumn * static_cast<float>(side);
        canvas.Icon("gQuestIconSmallKeyTex", cx + 118, top - 2, 30, true);
        canvas.Icon("gQuestIconDungeonBossKeyTex", cx + 168, top - 2, 30, true);
        canvas.Icon("gQuestIconDungeonMapTex", cx + 218, top - 2, 30, true);
        canvas.Icon("gQuestIconDungeonCompassTex", cx + 268, top - 2, 30, true);
    }
    for (size_t i = 0; i < std::size(kDungeons); ++i) {
        const Dungeon& dungeon = kDungeons[i];
        const float cx = x + kColumn * static_cast<float>(i / 7), y = top + 32 + kRow * static_cast<float>(i % 7);
        const std::string name = dungeon.name;
        canvas.Text(dungeon.shown, cx, y + 3, 24, kWhite, 0, 112);
        if (dungeon.small_keys) {
            const bool ring = Get(have, name + " Key Ring") > 0;
            const int keys = Get(have, name + " Small Key");
            canvas.Text(ring ? "All" : std::to_string(keys), cx + 133, y + 3, 24, ring || keys > 0 ? kWhite : kMissing, 0.5f);
        }
        if (dungeon.boss_key) {
            canvas.Icon("gQuestIconDungeonBossKeyTex", cx + 169, y, 28, Get(have, name + " Boss Key") > 0);
        }
        if (dungeon.map) {
            canvas.Icon("gQuestIconDungeonMapTex", cx + 219, y, 28, Get(have, name + " Map") > 0);
            canvas.Icon("gQuestIconDungeonCompassTex", cx + 269, y, 28, Get(have, name + " Compass") > 0);
        }
    }
}

void DrawButton(Canvas& canvas, char which, float x, float y, float size, bool have) {
    const bool a = which == 'A';
    canvas.Panel(x, y, size, size, size / 2, have ? FromHex(a ? 0x5A8CFF : 0xFFE632) : kDark,
                 have ? FromHex(a ? 0x2846C8 : 0xD29600) : kDark, have ? 1.0f : 0.45f);
    if (a) {
        canvas.Text("A", x + size / 2, y + size * 0.14f, size * 0.8f, have ? kWhite : kMissing, 0.5f);
    } else {
        canvas.Arrow(x + size * 0.25f, y + size * 0.25f, size * 0.5f, which, have ? FromHex(0x503200) : kMissing, 1);
    }
}

// A part of the page with a heading, only there if the seed shuffles it.
struct Section {
    const char *title, *icon;
    const Entry* entries;
    size_t count, in_row;
};

void DrawHyrule(Canvas& canvas, const Counts& have) {
    DrawThings(canvas, have, Quest(), kLeft, 76, 56, 5);
    for (size_t i = 0; i < std::size(kSongs); ++i) {
        const float cx = kLeft + 330 + 124.0f * static_cast<float>(i % 7), cy = 82.0f + 50.0f * static_cast<float>(i / 7);
        const bool known = Get(have, kSongs[i].name) > 0;
        canvas.Icon("gSongNoteTex", cx, cy, 36, known, FromHex(kSongs[i].color));
        canvas.Text(kSongs[i].shown, cx + 34, cy + 6, 25, known ? kWhite : kMissing, 0, 86);
    }
    DrawThings(canvas, have, Items(), kLeft, 196, 60, 20);

    constexpr float kTop = 384, kRight = kLeft + 690;
    DrawDungeons(canvas, have, kLeft, kTop);
    const bool buttons = Get(have, "Shuffled: Ocarina Buttons") > 0;
    float y = kTop;
    if (buttons) {
        canvas.Text("Ocarina", kRight, y + 5, 26, kGold);
        for (size_t i = 0; i < std::size(kButtons); ++i) {
            DrawButton(canvas, kButtons[i].shown[0], kRight + 110 + 52.0f * static_cast<float>(i), y - 3, 42,
                       Get(have, kButtons[i].name) > 0);
        }
        y += 56;
    }
    if (Get(have, "Shuffled: Boss Souls") > 0) {
        canvas.Text("Boss souls", kRight, y, 26, kGold);
        for (size_t i = 0; i < std::size(kBossSouls); ++i) {
            DrawEntry(canvas, "gBossSoul", kBossSouls[i].shown, kRight + 170.0f * static_cast<float>(i % 3),
                      y + 32 + 38.0f * static_cast<float>(i / 3), 34, 170, Get(have, kBossSouls[i].name) > 0);
        }
        y += 154;
    }
    // What leads from one world to the other. A seed has only one of them.
    for (const char* name : { "Banjo's House Key", "Saria's Note" }) {
        if (Get(have, name) > 0) {
            DrawEntry(canvas, name[0] == 'B' ? "Banjo's House Key" : "gItemIconZeldasLetterTex", name, kRight, y + 2, 34, 300, true);
        }
    }

    std::vector<Section> sections;
    const auto add = [&](const char* title, const char* icon, const auto& entries, size_t in_row) {
        if (Get(have, std::string("Shuffled: ") + title) > 0) {
            sections.push_back({ title, icon, std::data(entries), std::size(entries), in_row });
        }
    };
    add("Door Keys", "gQuestIconSmallKeyTex", kDoorKeys, 7);
    add("Bean Souls", "gItemIconMagicBeanTex", kBeanSouls, 7);
    add("Abilities", "", kAbilities, 7);
    float rows = 0;
    for (const Section& section : sections) {
        rows += static_cast<float>((section.count + section.in_row - 1) / section.in_row);
    }
    const float row = std::clamp((930 - 640 - 8 * static_cast<float>(sections.size())) / std::max(rows, 1.0f), 28.0f, 42.0f);
    y = 640;
    for (const Section& section : sections) {
        canvas.Text(section.title, kLeft, y + 4, 26, kGold, 0, 128);
        for (size_t i = 0; i < section.count; ++i) {
            const Entry& entry = section.entries[i];
            const std::string name = entry.name;
            const char* const icon = section.icon[0] != 0                            ? section.icon
                                     : name == "Link: Swim"                          ? "gItemIconScaleSilverTex"
                                     : name.starts_with("Link: Speak")               ? "gItemIconDekuNutTex"
                                     : name == "Link: Climb" || name == "Link: Grab" ? "gItemIconGoronsBraceletTex"
                                     : name == "Link: Crawl"                         ? "gItemIconBootsKokiriTex"
                                                                                     : "gQuestIconSmallKeyTex";
            DrawEntry(canvas, icon, entry.shown, kLeft + 136 + 153.0f * static_cast<float>(i % section.in_row),
                      y + row * static_cast<float>(i / section.in_row), std::min(row - 3, 34.0f), 153, Get(have, name) > 0);
        }
        y += row * static_cast<float>((section.count + section.in_row - 1) / section.in_row) + 8;
    }
}

void DrawIsle(Canvas& canvas, const Counts& have) {
    const Entry counted[] = {
        { "Jiggy", "Jiggy" },           { "5 Notes", "Notes" },
        { "Empty Honeycomb", "Empty Honeycomb" }, { "Cheato Page", "Cheato Page" },
        { "Doubloon", "Doubloon" },     { "Glowbo", "Glowbo" },
        { "Big Top Ticket", "Big Top Ticket" },   { "Bean", "Bean" },
        { "Green Relic", "Green Relic" },         { "Mumbo Token", "Mumbo Token" },
        { "Health Upgrade", "Health Upgrade" },
    };
    for (size_t i = 0; i < std::size(counted); ++i) {
        const int count = Get(have, counted[i].shown);
        const float cx = kLeft + 110.0f * static_cast<float>(i);
        canvas.Icon(counted[i].name, cx, 74, 50, count > 0);
        canvas.Text(std::to_string(count), cx + 53, 86, 28, count > 0 ? kWhite : kMissing, 0, 52);
    }
    for (int i = 0; i < 9; ++i) {
        const int count = Get(have, kJinjos[i]), family = i + 1;
        const float cx = kLeft + 88.0f * static_cast<float>(i);
        canvas.Icon(kJinjos[i], cx, 132, 46, count > 0);
        canvas.Text(std::to_string(count) + "/" + std::to_string(family), cx + 46, 144, 24,
                    count >= family ? kGold : count > 0 ? kWhite : kMissing, 0, 38);
    }
    const Entry single[] = { { "Chuffy", "Chuffy" },
                             { "Ice Key", "Ice Key" },
                             { "Blue Mystery Egg", "Blue Egg" },
                             { "Pink Mystery Egg", "Pink Egg" } };
    for (size_t i = 0; i < std::size(single); ++i) {
        DrawEntry(canvas, single[i].name, single[i].shown, kLeft + 806 + 100.0f * static_cast<float>(i), 136, 38, 102,
                  Get(have, single[i].name) > 0);
    }

    constexpr size_t kInRow = 7;
    constexpr float kMove = kWide / kInRow;
    for (size_t i = 0; i < std::size(kMoves); ++i) {
        const Move& move = kMoves[i];
        DrawEntry(canvas, move.name, move.shown != nullptr ? move.shown : move.name,
                  kLeft + kMove * static_cast<float>(i % kInRow), 192 + 41.0f * static_cast<float>(i / kInRow), 37, kMove,
                  Get(have, move.name) > 0);
    }

    constexpr float kTop = 526, kRow = 34.3f, kIcon = 32;
    const std::pair<const char*, float> titles[] = {
        { "World", 0 }, { "Mumbo", 186 }, { "Humba", 364 }, { "Trains", 552 }, { "Warp pads and silos", 700 }
    };
    for (const auto& [title, at] : titles) {
        canvas.Text(title, kLeft + at, kTop, 25, kGold);
    }
    for (size_t i = 0; i < std::size(kWorlds); ++i) {
        const World& world = kWorlds[i];
        const float y = kTop + 31 + kRow * static_cast<float>(i);
        if (world.name != nullptr) {
            DrawEntry(canvas, world.name, world.shown, kLeft, y, kIcon, 184, Get(have, world.name) > 0);
        } else {
            canvas.Text(world.shown, kLeft + 37, y + 5, 23, kWhite, 0, 140); // always open
        }
        if (world.mumbo != nullptr) {
            const std::string mumbo = std::string("Mumbo: ") + world.mumbo, humba = std::string("Humba: ") + world.humba;
            DrawEntry(canvas, mumbo, world.mumbo, kLeft + 186, y, kIcon, 176, Get(have, mumbo) > 0);
            DrawEntry(canvas, humba, world.humba, kLeft + 364, y, kIcon, 186, Get(have, humba) > 0);
        }
        for (size_t k = 0; k < world.stations.size(); ++k) {
            if (const Entry& station = world.stations[k]; station.name != nullptr) {
                const float width = world.stations[1].name != nullptr ? 72.0f : 130.0f;
                DrawEntry(canvas, "IoH: Train Station", station.shown, kLeft + 552 + width * static_cast<float>(k), y, kIcon, width,
                          Get(have, station.name) > 0);
            }
        }
        // The island has seven silos, on two rows.
        const bool many = world.ways.back().name != nullptr;
        for (size_t k = 0; k < world.ways.size() && world.ways[k].name != nullptr; ++k) {
            const Entry& way = world.ways[k];
            const float width = many ? 125.0f : 100.0f;
            DrawEntry(canvas, world.name != nullptr ? "MT: World Entry and Exit Warp Pad" : "IoH: Plateau Silo", way.shown,
                      kLeft + 700 + width * static_cast<float>(many ? k % 4 : k), many ? y + kRow * static_cast<float>(k / 4) : y,
                      kIcon, width, Get(have, way.name) > 0);
        }
    }
}
} // namespace

std::vector<std::string> OcarinaIcons() {
    std::vector<std::string> out = { "gSongNoteTex",
                                     "gQuestIconSmallKeyTex",
                                     "gQuestIconDungeonBossKeyTex",
                                     "gQuestIconDungeonMapTex",
                                     "gQuestIconDungeonCompassTex",
                                     "gItemIconBootsKokiriTex",
                                     "gBossSoul" };
    for (const auto* things : { &Quest(), &Items() }) {
        for (const Thing& thing : *things) {
            out.insert(out.end(), thing.icons.begin(), thing.icons.end());
        }
    }
    return out;
}

bool WritePictures(const Pictures& pictures) {
    const std::string part = CROSSOVER_PAGE_FILE ".part";
    {
        std::ofstream file(part, std::ios::binary);
        Put(file, kMark);
        Put(file, static_cast<uint32_t>(pictures.size()));
        for (const auto& [name, picture] : pictures) {
            Put(file, static_cast<uint32_t>(name.size()));
            file.write(name.data(), static_cast<std::streamsize>(name.size()));
            Put(file, static_cast<uint32_t>(picture.width));
            Put(file, static_cast<uint32_t>(picture.height));
            file.write(reinterpret_cast<const char*>(picture.dots.data()), static_cast<std::streamsize>(picture.dots.size()));
        }
        if (!file) {
            return false;
        }
    }
    std::error_code error;
    std::filesystem::rename(part, CROSSOVER_PAGE_FILE, error);
    return !error;
}

void SetReceived(Counts counts) {
    const std::lock_guard<std::mutex> lock(sMutex);
    sReceived = std::move(counts);
}

void SetOwn(const Counts& counts) {
    {
        const std::lock_guard<std::mutex> lock(sMutex);
        if (counts == sOwn) {
            return;
        }
        sOwn = counts;
    }
    std::string text;
    for (const auto& [name, count] : counts) {
        if (count > 0) {
            text += std::to_string(count) + " " + name + "\n";
        }
    }
    crossover_tell_owned(text.c_str());
}

int OtherHas(const std::string& name) {
    std::vector<char> text(static_cast<size_t>(crossover_other_owned(nullptr, 0)) + 1);
    crossover_other_owned(text.data(), static_cast<int>(text.size()));
    std::istringstream lines(text.data());
    int count = 0;
    for (std::string line; lines >> count && std::getline(lines >> std::ws, line);) {
        if (line == name) {
            return count;
        }
    }
    return 0;
}

Counts Collect() {
    Counts have, own;
    {
        const std::lock_guard<std::mutex> lock(sMutex);
        have = Expanded(sReceived);
        own = sOwn;
    }
    const int strength = Get(have, "Strength Upgrade");
    have["Strength Upgrade"] = 0;
    const auto add = [&have](const std::string& name, int count) { have[name] = std::max(have[name], count); };
    for (const auto& [name, count] : own) {
        add(name, count);
    }
    std::vector<char> text(static_cast<size_t>(crossover_other_owned(nullptr, 0)) + 1);
    crossover_other_owned(text.data(), static_cast<int>(text.size()));
    std::istringstream lines(text.data());
    int count = 0;
    for (std::string name; lines >> count && std::getline(lines >> std::ws, name);) {
        add(name, count);
    }
    // The first one only lets him grab if that is shuffled.
    add("Strength Upgrade", strength - (Get(have, "Shuffled: Link: Grab") > 0 ? 1 : 0));
    return have;
}

Picture Draw(const Counts& have, Page page) {
    if (!HavePictures()) {
        return {};
    }
    const bool hyrule = page == Page::Hyrule;
    Canvas canvas(1280, 960);
    canvas.Panel(18, 18, 1244, 924, 26, FromHex(hyrule ? 0x16382C : 0x4A2F14), FromHex(hyrule ? 0x0C1B1C : 0x1C1220), 0.95f);
    canvas.Text("Hyrule", 610, 28, hyrule ? 42 : 30, hyrule ? kGold : kMissing, 1);
    canvas.Text("Isle o' Hags", 670, 28, hyrule ? 30 : 42, hyrule ? kMissing : kGold);
    canvas.Text("R  Turn     B  Close", kLeft + kWide, 34, 22, kMissing, 1);
    if (hyrule) {
        DrawHyrule(canvas, have);
    } else {
        DrawIsle(canvas, have);
    }
    return canvas.Done();
}

Picture DrawSign(const char* button) {
    if (!HavePictures()) {
        return {};
    }
    const std::string text = "Both worlds";
    Canvas canvas(216, 48);
    canvas.Panel(0, 0, 216, 48, 24, FromHex(0x101018), FromHex(0x101018), 0.75f);
    canvas.Panel(8, 8, 32, 32, 8, FromHex(0x9A9AA6), FromHex(0x6A6A78), 1);
    canvas.Text(button, 24, 11, 26, kWhite, 0.5f);
    canvas.Text(text, 50, 11, 27, kWhite, 0, 154);
    return canvas.Done();
}
} // namespace crossover_page

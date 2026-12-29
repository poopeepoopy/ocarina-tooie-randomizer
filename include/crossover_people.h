// The people of each game who stand somewhere in the other one, once the houses' doors are
// open. Both games are built with this list. Nothing from either game is in it, only where
// it is in the player's own ROMs.
#pragma once
#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

// Tooie's, for Ocarina: that half of the program writes them into this file at its start, in
// this order: how many, then for each the sizes of its model and animation, then all of them.
// An existing file is not written again, so a change of the list needs a new name.
#define CROSSOVER_PEOPLE_FILE "people-1.bin"

struct CrossoverTooiePerson {
    const char* name; // as in the lines' scenes: V-NAME
    const char* says; // above what they say
    uint16_t model, animation;
    float height;        // in Ocarina's units; Link is 44 as a child and 68 grown
    float width;         // how far around them nobody can walk
    // Which of a choice in the model is drawn: its number, and the choice, from 1. 0: none.
    std::array<std::array<uint8_t, 2>, 4> choices = {};
    // So much of the start and the end of the animation is left out.
    uint8_t from = 0, until = 0;
    bool as_made = false; // the height is without the animation, for one that lies in the air
};
constexpr CrossoverTooiePerson kCrossoverTooiePeople[] = {
    { "MUMBO", "Mumbo", 0x665, 0x0B5, 62, 24 },
    { "MRSBOTTLES", "Mrs. Bottles", 0x90B, 0x445, 54, 22 },
    { "SPECCY", "Speccy", 0x919, 0x445, 38, 18 },
    { "GOGGLES", "Goggles", 0x91A, 0x4B7, 32, 18 },
    { "BOGGY", "Boggy", 0x8F1, 0x441, 66, 34 },
    { "MOGGY", "Moggy", 0x759, 0x242, 38, 18 },
    { "SOGGY", "Soggy", 0x75A, 0x244, 38, 18 },
    { "GROGGY", "Groggy", 0x75B, 0x246, 38, 22 },
    { "BLUBBER", "Captain Blubber", 0x6DB, 0x159, 74, 30 },
    { "JOLLY", "Jolly Roger", 0x6D6, 0x154, 72, 20 },
    { "PAWNO", "Pawno", 0x6C3, 0x115, 62, 20 },
    { "HONEYB", "Honey B", 0x918, 0x4AD, 66, 20 },
    { "CONGA", "Conga", 0x693, 0x0FE, 84, 32 },
    { "SABREMAN", "Sabreman", 0x7EF, 0x2F7, 60, 26 },
    { "BULLION", "Bullion Bill", 0x790, 0x2A5, 46, 24 },
    { "HEGGY", "Heggy", 0x914, 0x4A5, 56, 26 },
    { "LOGGO", "Loggo", 0x63E, 0x238, 60, 24 },
};

// Tooie's who only come into Ocarina's scenes, in a file like the other.
#define CROSSOVER_HELPERS_FILE "helpers-1.bin"
constexpr CrossoverTooiePerson kCrossoverTooieHelpers[] = {
    { "JINJOFLIES", "Jinjo", 0x643, 0x187, 46, 0, {}, 0, 0, true },
    { "JINJOHELPS", "Jinjo", 0x643, 0x0B1, 46, 0, {}, 0, 0, true },
};

// Ocarina's, for Tooie, by the names of their files.
struct CrossoverOcarinaPerson {
    const char* name;
    const char* object; // objects/object_...
    const char *skeleton, *animation;
    std::array<const char*, 3> pictures; // the ones that the game picks while it runs
    int head;            // the limb for the picture beside what they say, of those that are drawn; -1: all
    int voice;           // a face of Tooie's whose voice they have
    float size = 1.0f;
    float width = 60.0f; // in Tooie's units; Banjo is about 40 wide
    // A second part, such as a tail, and where it hangs.
    const char *more_skeleton = nullptr, *more_animation = nullptr;
    std::array<float, 3> more_at = {};
    const char* on_head = nullptr; // a display list that moves with the limb above
    // Somebody else's legs, for one who has none: their size, how far forward, and the color of the trousers.
    const char *legs = nullptr, *legs_animation = nullptr;
    float legs_size = 1.0f, legs_forward = 0.0f;
    std::array<uint8_t, 3> trousers = {};
    uint16_t only_in = 0; // the one map where they are, if not anywhere
};
constexpr CrossoverOcarinaPerson kCrossoverOcarinaPeople[] = {
    { "MALON", "ma1", "gMalonChildSkel", "gMalonChildIdleAnim", { "gMalonChildEyeOpenTex", "gMalonChildNeutralMouthTex", "" }, 14, 155 },
    { "TALON", "ta", "gTalonSkel", "gTalonStandAnim", { "gTalonEyeOpenTex", "gTalonHeadSkinTex", "" }, 13, 83 },
    { "INGO", "in", "gIngoSkel", "object_in_Anim_014CA8", { "gIngoEyeOpenTex", "gIngoHeadGradient2Tex", "" }, 14, 85 },
    { "ANJU", "ane", "gCuccoLadySkel", "/objects/object_os_anime/gObjOsAnim_1E7C", { "gCuccoLadyEyeOpenTex", "", "" }, 14, 175 },
    { "DAMPE", "tk", "gDampeSkel", "gDampeRestAnim", { "gDampeEyeOpenTex", "", "" }, 15, 100 },
    { "GURU", "fu", "gWindmillManSkel", "gWindmillManPlayStillAnim", { "gWindmillManEyeClosedTex", "gWindmillManMouthOpenTex", "" }, 13, 83, 1.0f, 100.0f },
    { "RUNNER", "mm", "gRunningManSkel", "gRunningManSitWaitAnim", { "gRunningManMouthClosedTex", "", "" }, 14, 71 },
    { "BEAN", "ms", "gBeanSalesmanSkel", "gBeanSalesmanEatingAnim", { "", "", "" }, -1, 71 },
    { "GRAVEBOY", "cs", "gGraveyardKidSkel", "gGraveyardKidIdleAnim", { "gGraveyardKidEyesOpenTex", "", "" }, 14, 177 },
    { "GORON", "oF1d_map", "gGoronSkel", "gGoronAnim_0021D0", { "gGoronCsEyeOpenTex", "gGoronCsMouthNeutralTex", "" }, 14, 71 },
    { "ZORA", "zo", "gZoraSkel", "gZoraHandsOnHipsTappingFootAnim", { "gZoraEyeOpenTex", "", "" }, 14, 152, 1.0f, 60.0f, nullptr, nullptr, {},
      nullptr, nullptr, nullptr, 1.0f, 0.0f, {}, 0x1A7 },
    { "GERUDO", "ge1", "gGerudoWhiteSkel", "gGerudoWhiteIdleAnim", { "gGerudoWhiteEyeOpenTex", "", "" }, 14, 64, 1.0f, 60.0f, nullptr, nullptr, {},
      "gGerudoWhiteHairstyleSpikyDL" },
    { "SOLDIER", "sd", "gEnHeishiSkel", "gEnHeishiIdleAnim", { "", "", "" }, 14, 40 },
    { "SCRUB", "dns", "gDntJijiSkel", "gDntJijiWaitAnim", { "gDntJijiEyeOpenTex", "", "" }, -1, 55 },
    { "COW", "cow", "gCowBodySkel", "gCowBodyChewAnim", { "", "", "" }, 1, 71, 1.0f, 110.0f, "gCowTailSkel", "gCowTailIdleAnim", { 0, 5700, -3600 } },
    { "DARUNIA", "du", "gDaruniaSkel", "gDaruniaDancingLoop1Anim", { "gDaruniaEyeOpenTex", "gDaruniaMouthHappyTex", "gDaruniaNoseHappyTex" }, 15, 174 },
    { "MASKS", "os", "gHappyMaskSalesmanSkel", "gHappyMaskSalesmanIdleAnim", { "gHappyMaskSalesmanEyeClosedTex", "", "" }, 7, 152, 1.0f, 60.0f, nullptr, nullptr, {},
      nullptr, "/objects/object_boj/object_boj_Skel_0000F0", "/objects/object_os_anime/gObjOsAnim_092C", 1.05f, 80.0f, { 80, 26, 92 } },
};

struct CrossoverPlace {
    uint16_t scene; // Ocarina's scene, or Tooie's map
    int16_t x, y, z;
    int16_t faces;  // degrees, from +z towards +x
};

// Free, flat places that Link can get to as a child and grown, with room for the largest of them.
constexpr CrossoverPlace kCrossoverOcarinaPlaces[] = {
    // Hyrule Field
    { 0x51, 742, -500, 13515, 270 },
    { 0x51, -5818, -300, 1775, 150 },
    { 0x51, 1042, -102, 9075, 345 },
    { 0x51, 1762, 371, 4175, 345 },
    { 0x51, -6158, -500, 6715, 345 },
    // Kakariko Village
    { 0x52, 909, 80, 950, 330 },
    // The graveyard
    { 0x53, 179, 120, -483, 285 },
    { 0x53, -241, 60, 717, 195 },
    { 0x53, -1101, 0, 57, 300 },
    // Zora's River
    { 0x54, -716, 100, -292, 285 },
    { 0x54, -1736, 100, 328, 135 },
    { 0x54, -1396, 100, -272, 345 },
    // Kokiri Forest
    { 0x55, -280, 0, 290, 210 },
    { 0x55, -1220, 0, -750, 60 },
    { 0x55, -740, 120, 970, 180 },
    // Lake Hylia
    { 0x57, -1844, -914, 2139, 345 },
    { 0x57, 336, -1268, 2639, 345 },
    { 0x57, -3924, -1088, 3619, 345 },
    // Gerudo Valley
    { 0x5A, -2416, 123, -50, 255 },
    { 0x5A, -1336, 73, 830, 210 },
    { 0x5A, -436, 8, 350, 300 },
    // Hyrule Castle
    { 0x5F, -668, 1450, 1799, 135 },
    { 0x5F, 912, 1109, 2799, 300 },
    // Death Mountain Trail
    { 0x60, -1985, 397, 769, 180 },
    { 0x60, -1065, 1112, 1269, 195 },
    // The crater
    { 0x61, 458, 1255, 1358, 330 },
    { 0x61, -2, 1233, 2158, 240 },
    // Goron City
    { 0x62, -1484, 520, -1148, 15 },
    // Lon Lon Ranch
    { 0x63, 170, 0, 166, 270 },
    { 0x63, -1170, 0, -1974, 345 },
    { 0x63, 1050, 0, -1294, 345 },
};

constexpr CrossoverPlace kCrossoverTooiePlaces[] = {
    // Spiral Mountain
    { 0xAF, -633, 0, 1995, 270 },
    { 0xAF, 2717, -96, 2645, 285 },
    { 0xAF, -383, -203, 5095, 210 },
    { 0xAF, 3067, 0, -355, 345 },
    // Wooded Hollow
    { 0x14F, -3580, -343, 1075, 345 },
    // Plateau
    { 0x152, -3471, 900, -2128, 75 },
    { 0x152, 1979, 0, -628, 345 },
    { 0x152, -4171, 43, 1672, 210 },
    { 0x152, 3329, 18, 1722, 225 },
    // Pine Grove
    { 0x154, -1372, 320, 2591, 225 },
    { 0x154, 1828, -200, -1109, 285 },
    { 0x154, 378, 221, 1841, 270 },
    // Cliff Top
    { 0x155, -2651, 698, 1960, 180 },
    // Wasteland
    { 0x15A, -50, -265, 2588, 240 },
    { 0x15A, -3700, 660, -2462, 75 },
    { 0x15A, -3100, 98, 1638, 135 },
    // Quagmire
    { 0x15C, 3042, 0, -25, 315 },
    { 0x15C, -2858, -20, -925, 165 },
    // Mayahem Temple
    { 0xB8, -332, 1195, -4827, 90 },
    { 0xB8, -4632, 0, 1223, 345 },
    { 0xB8, 4218, 1800, 223, 345 },
    { 0xB8, 1918, 1230, -1877, 225 },
    // Glitter Gulch Mine
    { 0xC7, 6077, -25, -5150, 345 },
    { 0xC7, 5977, 283, 1650, 345 },
    { 0xC7, -6473, 172, -3950, 135 },
    { 0xC7, -5923, 6, 3450, 315 },
    // Witchyworld
    { 0xD6, -1517, -950, 6412, 345 },
    { 0xD6, -2467, -163, -1488, 330 },
    { 0xD6, 533, -850, -7088, 345 },
    { 0xD6, 2933, -163, 862, 345 },
    // Jolly Roger's Lagoon
    { 0x1A7, -7450, 8600, -7130, 180 },
    { 0x1A7, -6600, 8600, -6850, 200 },
    { 0x1A7, -8180, 8600, -7200, 170 },
    { 0xED, 1125, 0, -975, 270 },
    { 0xED, -225, 0, -575, 120 },
    // Terrydactyland
    { 0x112, 6684, -325, 62, 270 },
    { 0x112, -7266, -52, -4838, 255 },
    { 0x112, 3434, 68, -8088, 330 },
    // Grunty Industries
    { 0x100, 4373, 53, 3626, 345 },
    // Hailfire Peaks, icy side
    { 0x128, 1301, 200, -381, 210 },
    // Cloud Cuckooland
    { 0x136, 14888, 4045, -14189, 300 },
    { 0x136, 6888, 1835, -2339, 60 },
    { 0x136, -7162, -474, 11161, 330 },
};

// Who stands where: the same for every start of a seed. at[i] is the place of person i, or -1.
template <size_t kPeople, size_t kPlaces>
std::array<int, kPeople> crossover_places(std::string_view seed, uint32_t game) {
    uint32_t state = 2166136261u ^ game; // FNV-1a, then xorshift
    for (const char c : seed) state = (state ^ static_cast<uint8_t>(c)) * 16777619u;
    if (state == 0) state = 1;
    const auto next = [&state](size_t below) {
        state ^= state << 13;
        state ^= state >> 17;
        state ^= state << 5;
        return static_cast<size_t>((state >> 4) % below);
    };
    for (int i = 0; i < 8; ++i) next(2);
    std::array<int, kPlaces> places{};
    for (size_t i = 0; i < kPlaces; ++i) places[i] = static_cast<int>(i);
    for (size_t i = kPlaces - 1; i > 0; --i) std::swap(places[i], places[next(i + 1)]);
    std::array<int, kPeople> at{};
    for (size_t i = 0; i < kPeople; ++i) at[i] = i < kPlaces ? places[i] : -1;
    return at;
}

// Ocarina's people in Tooie's world: as above, and then those who belong in one map trade places to be there.
inline auto crossover_tooie_places(std::string_view seed) {
    auto at = crossover_places<std::size(kCrossoverOcarinaPeople), std::size(kCrossoverTooiePlaces)>(seed, 1);
    for (size_t person = 0; person < at.size(); ++person) {
        const uint16_t map = kCrossoverOcarinaPeople[person].only_in;
        if (map == 0 || kCrossoverTooiePlaces[at[person]].scene == map) continue;
        int there = 0;
        for (const CrossoverPlace& place : kCrossoverTooiePlaces) there += place.scene == map;
        int skip = at[person] % there, place = 0;
        while (kCrossoverTooiePlaces[place].scene != map || skip-- > 0) ++place;
        for (int& other : at) {
            if (other == place) other = at[person];
        }
        at[person] = place;
    }
    return at;
}


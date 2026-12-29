// The status page: what the player has in both games, on one picture. Both games show the
// same one while they are paused.
#pragma once
#include <cstdint>
#include <map>
#include <string>
#include <vector>

// Ocarina writes the page's icons and letters into this file, from the player's own games;
// both games read it. All numbers little endian: "PGA1", how many, then for each the length
// of its name, the name, width, height, and its dots.
#define CROSSOVER_PAGE_FILE "status-page.bin"

namespace crossover_page {
struct Picture {
    int width = 0, height = 0;
    std::vector<uint8_t> dots; // red, green, blue, how solid
};
using Pictures = std::map<std::string, Picture>;
using Counts = std::map<std::string, int>;

// Letters are named "A" and so on, Ocarina's pictures as its textures, Tooie's as its items.
// These are Tooie's, each with the picture that the Banjo-Tooie pack of PopTracker has for it,
// without the folder "images" and the ".png". Without the pack they are drawn from the models.
struct TooieIcon {
    const char *name, *tracker;
};
extern const TooieIcon kTooieIcons[];
extern const int kTooieIconCount;
// And these are Ocarina's, without the folder.
std::vector<std::string> OcarinaIcons();

bool WritePictures(const Pictures& pictures);

// Every item the server has sent, by its name in the seed.
void SetReceived(Counts counts);
// How many of this the other game's own save has, as it told last: also what no page shows, such as kWasAdult.
int OtherHas(const std::string& name);
inline constexpr const char* kWasAdult = "Story: Adult"; // Link has slept for seven years
// What this game's own save has, for what isn't in the seed. The other game is told.
void SetOwn(const Counts& counts);

// Everything together, to see whether the page has to be drawn again.
Counts Collect();
// One of the two pages. Empty if the pictures aren't there yet.
enum class Page { Hyrule, Isle };
Picture Draw(const Counts& have, Page page);
// The small sign on the pause screen that says how to open it.
Picture DrawSign(const char* button);
} // namespace crossover_page

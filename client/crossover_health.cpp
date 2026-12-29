// Health Link: what Link and Banjo each have left of their health is one number.
#include <algorithm>
#include <atomic>
#include <cstdint>

#include "crossover_client.h"

namespace {
constexpr int64_t kFull = 1000000;
std::atomic<bool> g_linked{ false };
std::atomic<bool> g_playing{ false }; // since this game last took the number
} // namespace

extern "C" void crossover_link_health(int on) {
    g_linked = on != 0;
}

extern "C" void crossover_health_paused(void) {
    g_playing = false;
}

// This keeps the number as it came until the health changes. Else going through a door and
// back would heal, as hearts and honeycombs are rounded up.
extern "C" int crossover_share_health(int health, int most, int smallest) {
    static int64_t left = kFull;
    static int last_health = 0, last_most = 0;
    if (!crossover_active() || most <= 0) {
        g_playing = false;
        return health;
    }
    const auto measure = [&] { left = std::clamp<int64_t>(health * kFull / most, 0, kFull); };
    if (!g_playing.exchange(true)) {
        const int from_other = crossover_shared_health();
        if (g_linked && from_other >= 0) {
            left = from_other;
            // One less, for what was lost in dividing.
            const int64_t exact = std::max<int64_t>(left * most - most, 1);
            const int64_t step = kFull * smallest;
            health = static_cast<int>(std::min<int64_t>((exact + step - 1) / step * smallest, most));
        } else {
            measure();
        }
    } else if (health != last_health || most != last_most) {
        measure();
    }
    last_health = health;
    last_most = most;
    crossover_set_shared_health(static_cast<int>(left));
    return health;
}

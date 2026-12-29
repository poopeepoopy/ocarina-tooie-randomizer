// What each game plays when one of its items is found, for when that happens in the
// other game. Each writes its own at start, from the player's files; the other mixes
// them into what it plays. Both games are compiled with this.
#pragma once
#include <algorithm>
#include <array>
#include <atomic>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iterator>
#include <mutex>
#include <string_view>
#include <vector>

// A file: "XSN1", then how many frames each sound has, then the sounds one after the
// other. Low byte first; a frame is 16 bits left and 16 bits right.
#define CROSSOVER_TOOIE_SOUNDS_FILE "banjos-sounds.bin"
#define CROSSOVER_OCARINA_SOUNDS_FILE "links-sounds.bin"
inline constexpr char kCrossoverSoundsMark[4] = { 'X', 'S', 'N', '1' };
inline constexpr uint32_t kCrossoverSoundRate = 32000;

// Named after what makes Tooie play it.
enum CrossoverTooieSound {
    kSoundItem, // keys and other single things
    kSoundJiggy,
    kSoundJinjo,
    kSoundPage,
    kSoundNotes,
    kSoundClef,
    kSoundHoneycomb,
    kSoundHoneyB,
    kSoundTicket,
    kSoundNest,
    kSoundShoes,
    kSoundJamjars,
    kSoundMumbo,
    kSoundHumba,
    kSoundJig, // Banjo and Kazooie's dance
    kSoundWrong,
    kTooieSounds
};
enum CrossoverOcarinaSound { kSoundLarge, kSoundSmall, kSoundHeart, kOcarinaSounds };

namespace crossover_sounds {
struct Named {
    std::string_view name; // as in the seed; a star at either end stands for anything
    int sound;
};
inline constexpr Named kTooieItems[] = {
    { "Jiggy", kSoundJiggy },
    { "*Jinjo", kSoundJinjo },
    { "Jinjo*", kSoundJinjo },
    { "Cheato Page", kSoundPage },
    { "Cheato Reward*", kSoundPage },
    { "5 Notes", kSoundNotes },
    { "*Clef", kSoundClef },
    { "Empty Honeycomb", kSoundHoneycomb },
    { "Health Upgrade", kSoundHoneyB },
    { "Big Top Ticket", kSoundTicket },
    { "*Nest", kSoundNest },
    { "*Trap", kSoundWrong },
    { "Banjo's House Key", kSoundJig },
    { "Springy Step Shoes", kSoundShoes },
    { "Turbo Trainers", kSoundShoes },
    { "Claw Clamber Boots", kSoundShoes },
    { "Progressive Shoes", kSoundShoes },
    { "Mumbo:*", kSoundMumbo },
    { "Humba:*", kSoundHumba },
    { "Doubloon", kSoundItem },
    { "Green Relic", kSoundItem },
    { "Bean", kSoundItem },
    { "Glowbo", kSoundItem },
    { "Mumbo Token", kSoundItem },
    { "Ice Key", kSoundItem },
    { "*Mystery Egg", kSoundItem },
    { "Big-O Pants", kSoundItem },
    { "Chuffy", kSoundItem },
    { "*Train Station", kSoundItem },
    { "*Silo", kSoundItem },
    { "*Warp Pad", kSoundItem },
    { "Grunty Warp Spell", kSoundItem },
    { "Mayahem Temple", kSoundItem },
    { "Glitter Gulch Mine", kSoundItem },
    { "Witchyworld", kSoundItem },
    { "Jolly Roger's Lagoon", kSoundItem },
    { "Terrydactyland", kSoundItem },
    { "Grunty Industries", kSoundItem },
    { "Hailfire Peaks", kSoundItem },
    { "Cloud Cuckooland", kSoundItem },
    { "Cauldron Keep", kSoundItem },
    { "*", kSoundJamjars }, // the rest is what Banjo and Kazooie learn
};
// Ocarina has one fanfare for what matters, and a short one for what there is a lot of.
inline constexpr Named kOcarinaItems[] = {
    { "Heart Container", kSoundHeart },     { "Double Defense", kSoundHeart }, { "Piece of Heart*", kSoundSmall },
    { "Gold Skulltula Token", kSoundSmall }, { "*Rupee", kSoundSmall },         { "*Rupees", kSoundSmall },
    { "Recovery Heart", kSoundSmall },      { "Arrows (*", kSoundSmall },      { "Bombs (*", kSoundSmall },
    { "Deku Seeds (*", kSoundSmall },       { "Deku Nuts (*", kSoundSmall },   { "Deku Stick (*", kSoundSmall },
    { "Bombchus (*", kSoundSmall },         { "Ice Trap", kSoundSmall },       { "*", kSoundLarge },
};

constexpr bool Matches(std::string_view known, std::string_view name) {
    if (known.front() == '*') {
        known.remove_prefix(1);
        return name.size() >= known.size() && name.substr(name.size() - known.size()) == known;
    }
    if (known.back() == '*') {
        known.remove_suffix(1);
        return name.substr(0, known.size()) == known;
    }
    return known == name;
}
template <size_t N> constexpr int Find(const Named (&items)[N], std::string_view name) {
    for (const Named& item : items) {
        if (Matches(item.name, name)) {
            return item.sound;
        }
    }
    return 0;
}

inline bool Write(const char* path, const std::vector<std::vector<int16_t>>& sounds) {
    std::vector<uint8_t> out(kCrossoverSoundsMark, kCrossoverSoundsMark + 4);
    const auto put = [&out](uint32_t v, int bytes) {
        for (int i = 0; i < bytes; ++i) {
            out.push_back(static_cast<uint8_t>(v >> (8 * i)));
        }
    };
    for (const std::vector<int16_t>& sound : sounds) {
        put(static_cast<uint32_t>(sound.size() / 2), 4);
    }
    for (const std::vector<int16_t>& sound : sounds) {
        for (const int16_t v : sound) {
            put(static_cast<uint16_t>(v), 2);
        }
    }
    std::ofstream file(path, std::ios::binary);
    file.write(reinterpret_cast<const char*>(out.data()), static_cast<std::streamsize>(out.size()));
    return static_cast<bool>(file.flush());
}

inline std::vector<std::vector<int16_t>> Read(const char* path, size_t count) {
    std::ifstream file(path, std::ios::binary);
    const std::vector<char> in((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    size_t at = 4 + 4 * count;
    if (in.size() < at || std::memcmp(in.data(), kCrossoverSoundsMark, 4) != 0) {
        return {};
    }
    const auto get = [&in](size_t from, int bytes) {
        uint32_t v = 0;
        for (int i = 0; i < bytes; ++i) {
            v |= static_cast<uint32_t>(static_cast<uint8_t>(in[from + i])) << (8 * i);
        }
        return v;
    };
    std::vector<std::vector<int16_t>> sounds(count);
    for (size_t k = 0; k < count; ++k) {
        const size_t values = size_t{ 2 } * get(4 + 4 * k, 4);
        if (values > (in.size() - at) / 2) {
            return {};
        }
        for (size_t i = 0; i < values; ++i, at += 2) {
            sounds[k].push_back(static_cast<int16_t>(get(at, 2)));
        }
    }
    return sounds;
}

// Plays one of the other game's sounds over this game's own.
class Player {
  public:
    Player(const char* path, size_t count) : path(path), count(count) {
    }
    // False if there is nothing to play, as when the other game hasn't written it yet.
    bool Play(int sound) {
        const std::lock_guard<std::mutex> lock(mutex);
        if (sounds.empty()) {
            sounds = Read(path, count);
        }
        if (sound < 0 || static_cast<size_t>(sound) >= sounds.size() || sounds[sound].empty()) {
            return false;
        }
        current = sound;
        at = 0.0;
        return true;
    }
    // Any kind of samples, two for each frame; order: which of them is the left one.
    // The game itself goes down to a part of its volume meanwhile, and comes back after.
    template <typename T> void Mix(T* samples, size_t frames, uint32_t rate, float volume, int left, float quiet) {
        const std::unique_lock<std::mutex> lock(mutex, std::try_to_lock);
        if (!lock.owns_lock()) {
            return;
        }
        for (size_t i = 0; i < frames && (current >= 0 || own < 1.0f); ++i) {
            float value[2] = {};
            if (current >= 0) {
                const std::vector<int16_t>& sound = sounds[current];
                const size_t frame = static_cast<size_t>(at);
                if (2 * frame + 3 >= sound.size()) {
                    current = -1;
                } else {
                    const float part = static_cast<float>(at - static_cast<double>(frame));
                    for (int side = 0; side < 2; ++side) {
                        value[side] = (static_cast<float>(sound[2 * frame + side]) * (1.0f - part) +
                                       static_cast<float>(sound[2 * frame + 2 + side]) * part) * volume;
                    }
                    at += static_cast<double>(kCrossoverSoundRate) / rate;
                }
            }
            own = current >= 0 ? std::max(quiet, own - 0.002f) : std::min(1.0f, own + 0.0001f);
            for (int side = 0; side < 2; ++side) {
                T& sample = samples[2 * i + (side ^ left)];
                sample = static_cast<T>(std::clamp(static_cast<float>(sample) * own + value[side], -32768.0f, 32767.0f));
            }
        }
    }

  private:
    const char* const path;
    const size_t count;
    std::mutex mutex;
    std::vector<std::vector<int16_t>> sounds;
    int current = -1;
    double at = 0.0;
    float own = 1.0f;
};
} // namespace crossover_sounds

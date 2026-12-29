#include "crossover_needs.h"

#include <cstdlib>

namespace {

struct Kind {
    const char* name;
    const char* one;
    const char* many;
    std::vector<int64_t> items;
};

// The ids are the apworld's: Ocarina's in ocarina/Items.py, Tooie's in tooie/Items.py,
// and from 1239000 in oot_tooie/__init__.py.
const Kind kKindTable[CrossoverItems::kKinds] = {
    { "hag1", "victory over Hag 1", "victories over Hag 1", { 1239003 } },
    { "jiggy", "Jiggy", "Jiggies", { 1230515 } },
    { "minigame", "minigame won", "minigames won", { 1239005 } },
    { "boss", "Banjo-Tooie boss beaten", "Banjo-Tooie bosses beaten", { 1239004 } },
    { "jinjo", "Jinjo family", "Jinjo families", { 1239006 } },
    { "token", "Mumbo Token", "Mumbo Tokens", { 1230798 } },
    { "stone", "Spiritual Stone", "Spiritual Stones", { 124, 125, 126 } },
    { "medallion", "Medallion", "Medallions", { 127, 128, 129, 130, 131, 132 } },
    { "reward", "dungeon reward", "dungeon rewards", { 124, 125, 126, 127, 128, 129, 130, 131, 132 } },
    { "triforce", "Triforce Piece", "Triforce Pieces", { 194 } },
};

} // namespace

void CrossoverItems::Clear() {
    for (int& count : counts_) count = 0;
}

void CrossoverItems::Add(int64_t item) {
    for (int kind = 0; kind < kKinds; ++kind) {
        for (const int64_t id : kKindTable[kind].items) {
            if (id == item) ++counts_[kind];
        }
    }
}

int CrossoverItems::Count(int kind) const {
    return counts_[kind];
}

CrossoverNeeds::CrossoverNeeds(const std::string& text) {
    for (size_t start = 0; start < text.size();) {
        size_t end = text.find(',', start);
        if (end == std::string::npos) end = text.size();
        const std::string part = text.substr(start, end - start);
        const size_t colon = part.find(':');
        const int count = colon == std::string::npos ? 0 : std::atoi(part.c_str() + colon + 1);
        int kind = 0;
        while (kind < CrossoverItems::kKinds && part.substr(0, colon) != kKindTable[kind].name) ++kind;
        if (count > 0 && kind < CrossoverItems::kKinds) {
            needs_.push_back({ kind, count });
        } else {
            never_ = true;
        }
        start = end + 1;
    }
}

bool CrossoverNeeds::Empty() const {
    return needs_.empty() && !never_;
}

bool CrossoverNeeds::Met(const CrossoverItems& items) const {
    for (const Need& need : needs_) {
        if (items.Count(need.kind) < need.count) return false;
    }
    return !never_;
}

std::string CrossoverNeeds::Text() const {
    if (never_) return "nothing";
    std::string text;
    for (size_t i = 0; i < needs_.size(); ++i) {
        const Kind& kind = kKindTable[needs_[i].kind];
        text += i == 0 ? "" : i + 1 == needs_.size() ? " and " : ", ";
        text += needs_[i].kind == 0 ? "a " : std::to_string(needs_[i].count) + " ";
        text += needs_[i].count == 1 ? kind.one : kind.many;
    }
    return text;
}

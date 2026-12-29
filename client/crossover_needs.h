// What opens the rainbow bridge, Ganon's boss key, Hag 1 and Ganon's door, and what wins a
// Triforce Hunt. The seed gives each as text, such as "medallion:6,jiggy:40": how many of a
// kind of item it takes. Every kind is counted from the items that the server has sent this
// slot, so both games always agree. apworld/oot_tooie/win.py writes the texts.
#pragma once
#include <stdint.h>

#include <string>
#include <vector>

// "Hag 1 Defeated". Tooie sends it, and its item is always the "hag1" kind.
constexpr int64_t kCrossoverHag1Location = 1239101;
// crossover_goal in the slot data.
enum { CROSSOVER_GOAL_GANON_AND_HAG1, CROSSOVER_GOAL_GANON, CROSSOVER_GOAL_HAG1, CROSSOVER_GOAL_TRIFORCE_HUNT };

class CrossoverItems {
  public:
    static constexpr int kKinds = 10;
    void Clear();
    void Add(int64_t item);
    int Count(int kind) const;

  private:
    int counts_[kKinds] = {};
};

class CrossoverNeeds {
  public:
    // Empty text needs nothing. Text that can't be read, such as "never", is never met.
    explicit CrossoverNeeds(const std::string& text = "");
    bool Empty() const;
    bool Met(const CrossoverItems& items) const;
    // For reading: "6 Medallions and 40 Jiggies".
    std::string Text() const;

  private:
    struct Need {
        int kind;
        int count;
    };
    std::vector<Need> needs_;
    bool never_ = false;
};

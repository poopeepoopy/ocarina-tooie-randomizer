// The crossover's own save: which game is being played, and the randomizer both games'
// files belong to (crossover-save.ini). The title screen that asks is Ocarina's
// (soh/CrossoverTitle.cpp).
#pragma once
#include <windows.h>

#include <string>

#include "crossover_api.h"

struct StartChoice {
    bool new_game = false;
    bool archipelago = false;
    int32_t playing = CROSSOVER_OOT; // -1: the seed says
    std::string server, password, slot; // UTF-8
};

// Reads what was chosen the last time. True if there is a game to continue.
bool open_shared_save(const std::wstring& folder, StartChoice& last);
// Goes on with the last game, or starts one: then both games' files are moved aside first.
// False if that failed, and then nothing has changed.
bool begin(StartChoice& choice);
int32_t random_game();

void save_playing(int32_t game);

// What the shared save knows about each game. A new game clears them.
enum class SaveFlag {
    DoorKnown, // its own door has been used
    Open,      // it may be played (see open_game in crossover_api.h)
    GoalDone,
};
bool load_flag(SaveFlag flag, int32_t game);
void save_flag(SaveFlag flag, int32_t game);

void save_started(); // there is a game to continue

std::wstring widen(const char* utf8);

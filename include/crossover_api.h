// The interface between the host program and the two games, which are DLLs.
#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif

#define CROSSOVER_ABI 6
// The items that open each game in a seed that starts in the other (apworld/).
enum { CROSSOVER_SARIAS_NOTE = 1239001, CROSSOVER_BANJOS_KEY = 1239002 };
enum { CROSSOVER_OOT = 0, CROSSOVER_TOOIE = 1, CROSSOVER_GAMES = 2 };

// What the player chose on the title screen, or the time before. Text is UTF-8, never null.
typedef struct CrossoverSetup {
    int32_t started;     // there is a game to continue
    int32_t playing;     // and this is the one that was played last
    int32_t new_game;    // for information: a game without a file always starts one
    int32_t archipelago; // 1: connect to a server, 0: play without a randomizer
    const char* server;
    const char* slot;
    const char* password;
} CrossoverSetup;

typedef struct CrossoverChoice {
    int32_t new_game;    // or else the last one goes on, and only server and password count
    int32_t archipelago;
    int32_t start_in;    // without a seed: the game, or -1 for either
    const char* server;
    const char* slot;
    const char* password;
} CrossoverChoice;

typedef struct CrossoverHost {
    uint32_t abi;
    int32_t game; // which game this table was given to
    // Puts the game's window inside the host window. Call on the thread that
    // owns the window, once, right after creating it.
    void(__cdecl* adopt_window)(int32_t game, void* hwnd);
    // Whether the game is the one being played. Any thread.
    int32_t(__cdecl* is_active)(int32_t game);
    // Whether the host is closing: a paused game must resume so it can exit.
    int32_t(__cdecl* is_quitting)(void);
    // The player went through this game's door. Returns at once.
    void(__cdecl* use_door)(int32_t game);
    void(__cdecl* log)(int32_t game, const char* text);
    const CrossoverSetup* setup;
    // Whether the game shows something to play. Until it does, the host covers
    // it with a "starting" screen and it runs even while the other is played.
    void(__cdecl* set_ready)(int32_t game, int32_t ready);
    // Whether to put the player at this game's door, having come through the other
    // game's. True once, and only when this game's own door has been used before.
    int32_t(__cdecl* take_arrival)(int32_t game);
    // A new game with a seed: the game that the seed starts in. Until a game has
    // said so, neither is being played.
    void(__cdecl* start_in)(int32_t game);
    // A line for the "starting" screen, such as a connection problem.
    void(__cdecl* status)(int32_t game, const char* text);
    // The game may be played from now on: the seed starts in it, or its item was
    // found. Either game says so, as both are sent every item. Until then the
    // door to it stays closed. Without a seed, both are open.
    void(__cdecl* open_game)(int32_t game);
    int32_t(__cdecl* is_open)(int32_t game);
    // The game's own goal is done. Returns whether both games' now are.
    int32_t(__cdecl* goal_reached)(int32_t game);
    // How much is left of the health of whoever is played, in millionths. Only the game
    // being played changes it. Below 0 until one has.
    void(__cdecl* set_health)(int32_t game, int32_t left);
    int32_t(__cdecl* health)(void);
    // For the status page: what the game's own save has, as lines of a number and a name.
    // The host keeps a copy.
    void(__cdecl* tell_owned)(int32_t game, const char* text);
    // The same from the other game. Writes as much as fits, with a zero at the end, and
    // returns the whole length without it.
    int32_t(__cdecl* other_owned)(int32_t game, char* out, int32_t size);
    // Whether Ocarina has to show the title screen for both games. Tooie only starts after it.
    int32_t(__cdecl* choosing)(void);
    // What was chosen there; setup is as it says from then on. For a new game, both games'
    // files are moved aside. 0 if that failed, and then nothing has changed.
    int32_t(__cdecl* choose)(const CrossoverChoice* choice);
} CrossoverHost;

// Exported by each game DLL as "crossover_main": runs the game, and returns
// when it ends. The host calls it on a thread of its own.
typedef int(__cdecl* CrossoverMain)(const CrossoverHost* host);
// Exported by Tooie's DLL as "crossover_prepare": writes the files that the title screen needs
// from the player's own ROM, if they aren't there yet. Before either game runs.
typedef void(__cdecl* CrossoverPrepare)(void);

#ifdef __cplusplus
}
#endif

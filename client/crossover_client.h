// What a game calls. Each game DLL compiles crossover_client.cpp into itself.
#pragma once
#include "crossover_api.h"
#ifdef __cplusplus
extern "C" {
#endif
int crossover_active(void);       // 1 when this game is being played
int crossover_should_pause(void); // 1 while the other game is played, once this one is ready
int crossover_is_quitting(void);  // 1 once the program is closing
void crossover_adopt_window(void* hwnd);
void crossover_use_door(void);
void crossover_log(const char* text);
const CrossoverSetup* crossover_setup(void); // null outside the crossover
int crossover_choosing(void); // for the title screen; see crossover_api.h
int crossover_choose(const CrossoverChoice* choice);
void crossover_set_ready(int ready);
int crossover_ready(void);   // what this game last set
int crossover_audible(void); // 1 when this game is played and ready
int crossover_take_arrival(void);
void crossover_start_in(int game); // CROSSOVER_OOT or CROSSOVER_TOOIE, from the seed
void crossover_status(const char* text);
void crossover_open_game(int game);  // the seed starts in it, or the item that opens it was found
int crossover_door_open(void);       // whether the other game may be played
// This game's own goal is done, in a seed with this crossover_goal (0 both games,
// 1 Ocarina, 2 Tooie). 1 when that finishes the seed.
int crossover_goal_reached(int seed_goal);
// Health Link (crossover_health.cpp). On or off, from the seed; off at first.
void crossover_link_health(int on);
// Call it in every frame that this game is played, with its health, the most it can be, and
// the smallest step of it. Returns the health to have now, which the other game may have changed.
int crossover_share_health(int health, int most, int smallest);
void crossover_set_shared_health(int left); // for that
int crossover_shared_health(void);
void crossover_health_paused(void); // for the two below
// For the status page (crossover_page.cpp); see tell_owned and other_owned in crossover_api.h.
void crossover_tell_owned(const char* text);
int crossover_other_owned(char* out, int size);
// Blocks while the other game is played. For a thread that owns no window.
void crossover_wait(void);
// One short turn of waiting, for a thread that owns a window: answers its messages.
void crossover_stand_by(void);
#ifdef __cplusplus
}
#endif

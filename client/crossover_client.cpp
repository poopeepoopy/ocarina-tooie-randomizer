#define WIN32_LEAN_AND_MEAN
#include <windows.h>

#include <atomic>
#include <cstdlib>
#include <string>

#include "crossover_client.h"

extern "C" int crossover_game_main(int argc, char** argv); // the game's own main

static const CrossoverHost* g_host = nullptr;
static std::atomic<int> g_ready{ 0 };

extern "C" __declspec(dllexport) int __cdecl crossover_main(const CrossoverHost* host) {
    if (host == nullptr || host->abi != CROSSOVER_ABI) return -1;
    g_host = host;
#ifdef CROSSOVER_TOOIE_GAME
    // The port's own switches for starting by itself.
    const CrossoverSetup& setup = *host->setup;
    const std::string connect = setup.archipelago
                                    ? std::string(setup.server) + ";" + setup.slot + ";" + setup.password
                                    : std::string("offline");
    _putenv_s("BT_AP_CONNECT", connect.c_str());
    static char game_switch[] = "--game", game_id[] = "bt";
#endif
    static char name[] = "crossover";
#ifdef CROSSOVER_TOOIE_GAME
    char* argv[] = { name, game_switch, game_id, nullptr };
    return crossover_game_main(3, argv);
#else
    char* argv[] = { name, nullptr };
    return crossover_game_main(1, argv);
#endif
}

extern "C" int crossover_active(void) {
    return g_host == nullptr || g_host->is_active(g_host->game);
}
extern "C" int crossover_should_pause(void) {
    return !crossover_active() && g_ready.load() && !g_host->is_quitting();
}
extern "C" int crossover_is_quitting(void) {
    return g_host != nullptr && g_host->is_quitting();
}
extern "C" void crossover_adopt_window(void* hwnd) {
    if (g_host != nullptr) g_host->adopt_window(g_host->game, hwnd);
}
extern "C" void crossover_use_door(void) {
    if (g_host == nullptr) return;
    g_host->use_door(g_host->game);
    // The host switches on its own thread. Until then, nothing more of this game
    // should be seen.
    for (int i = 0; i < 200 && crossover_active() && !crossover_is_quitting(); ++i) Sleep(5);
}
extern "C" void crossover_log(const char* text) {
    if (g_host != nullptr) g_host->log(g_host->game, text);
}
extern "C" const CrossoverSetup* crossover_setup(void) {
    return g_host != nullptr ? g_host->setup : nullptr;
}
extern "C" int crossover_choosing(void) {
    return g_host != nullptr && g_host->choosing();
}
extern "C" int crossover_choose(const CrossoverChoice* choice) {
    return g_host != nullptr && g_host->choose(choice);
}
extern "C" void crossover_set_ready(int ready) {
    if (g_ready.exchange(ready) != ready && g_host != nullptr) g_host->set_ready(g_host->game, ready);
}
extern "C" int crossover_ready(void) {
    return g_ready.load();
}
extern "C" int crossover_audible(void) {
    return g_ready.load() && crossover_active();
}
extern "C" int crossover_take_arrival(void) {
    return g_host != nullptr && g_host->take_arrival(g_host->game);
}
extern "C" void crossover_start_in(int game) {
    if (g_host != nullptr) g_host->start_in(game);
}
extern "C" void crossover_status(const char* text) {
    if (g_host != nullptr) g_host->status(g_host->game, text);
}
extern "C" void crossover_open_game(int game) {
    if (g_host != nullptr) g_host->open_game(game);
}
extern "C" int crossover_door_open(void) {
    return g_host != nullptr && g_host->is_open(1 - g_host->game);
}
extern "C" int crossover_goal_reached(int seed_goal) {
    if (g_host == nullptr) return 1;
    const int both = g_host->goal_reached(g_host->game);
    return seed_goal == 0 ? both : seed_goal == g_host->game + 1;
}
extern "C" void crossover_set_shared_health(int left) {
    if (g_host != nullptr) g_host->set_health(g_host->game, left);
}
extern "C" int crossover_shared_health(void) {
    return g_host != nullptr ? g_host->health() : -1;
}
extern "C" void crossover_tell_owned(const char* text) {
    if (g_host != nullptr) g_host->tell_owned(g_host->game, text);
}
extern "C" int crossover_other_owned(char* out, int size) {
    if (g_host != nullptr) return g_host->other_owned(g_host->game, out, size);
    if (size > 0) out[0] = 0;
    return 0;
}
extern "C" void crossover_wait(void) {
    crossover_health_paused();
    while (crossover_should_pause()) Sleep(5);
}
extern "C" void crossover_stand_by(void) {
    crossover_health_paused();
    MSG msg;
    while (PeekMessageW(&msg, nullptr, 0, 0, PM_REMOVE)) {
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    Sleep(10);
}

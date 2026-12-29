// A stand-in game for testing the host. Both fakes define the same global names
// on purpose, as the real games do. Shape follows the real ones: OOT pumps its
// window on its game thread; Tooie has a window thread and a separate game thread.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <atomic>
#include <cstdio>
#include <thread>
#include "crossover_client.h"

std::atomic<int> gFrames{ 0 };
std::atomic<bool> gRunning{ true };
char gName[] = GAME_NAME;

static bool title_key(WPARAM w);
static LRESULT CALLBACK proc(HWND h, UINT m, WPARAM w, LPARAM l) {
    if (m == WM_CLOSE) { gRunning = false; return 0; }
    if (m == WM_KEYDOWN && title_key(w)) return 0;
    if (m == WM_KEYDOWN && w == 'D') { crossover_use_door(); return 0; }
    if (m == WM_KEYDOWN && w == 'S') { crossover_open_game(CROSSOVER_OOT); return 0; } // its item was found
    if (m == WM_KEYDOWN && w == 'G') { crossover_log(crossover_goal_reached(0) ? "seed finished" : "not finished yet"); return 0; }
    if (m == WM_PAINT) {
        PAINTSTRUCT p; HDC dc = BeginPaint(h, &p); RECT r; GetClientRect(h, &r);
        HBRUSH b = CreateSolidBrush(COLOUR); FillRect(dc, &r, b); DeleteObject(b); EndPaint(h, &p); return 0;
    }
    return DefWindowProcA(h, m, w, l);
}
// The title screen: N a new game in Ocarina, A one with a seed, C goes on.
static bool title_key(WPARAM w) {
    if (!crossover_choosing()) return false;
    const CrossoverSetup last = *crossover_setup();
    const CrossoverChoice choice = { w != 'C', w == 'A', CROSSOVER_OOT, last.server, w == 'A' ? "Player" : last.slot, last.password };
    if ((w == 'N' || w == 'A' || w == 'C') && crossover_choose(&choice)) crossover_set_ready(0);
    return true;
}
static void pump() { MSG m; while (PeekMessageA(&m, nullptr, 0, 0, PM_REMOVE)) { TranslateMessage(&m); DispatchMessageA(&m); } }

extern "C" int crossover_game_main(int, char**) {
    WNDCLASSA wc{}; wc.lpfnWndProc = proc; wc.hInstance = GetModuleHandle(nullptr); wc.lpszClassName = GAME_NAME;
    RegisterClassA(&wc);
    HWND h = CreateWindowA(GAME_NAME, GAME_NAME, WS_OVERLAPPEDWINDOW, 50, 50, 640, 480, nullptr, nullptr, wc.hInstance, nullptr);
    ShowWindow(h, SW_SHOW);
    crossover_adopt_window(h);
#ifdef SEPARATE_GAME_THREAD
    std::thread game([] { while (gRunning) { crossover_wait(); ++gFrames; Sleep(16); } });
#endif
    const CrossoverSetup* const setup = crossover_setup();
    if (crossover_choosing()) crossover_set_ready(1);
    while (gRunning && crossover_choosing()) { pump(); Sleep(16); }
    char line[200];
    std::snprintf(line, sizeof line, "setup started=%d new=%d ap=%d %s|%s|%s", setup->started, setup->new_game, setup->archipelago, setup->server, setup->slot, setup->password);
    crossover_log(line);
    const DWORD start = GetTickCount();
    crossover_status("Connecting...");
    DWORD last = start;
    while (gRunning) {
        pump();
#ifndef SEPARATE_GAME_THREAD
        if (!crossover_should_pause()) ++gFrames;
#endif
        Sleep(16);
        if (!crossover_ready() && GetTickCount() - start > READY_MS) { crossover_status(""); crossover_set_ready(1); }
#ifdef SEPARATE_GAME_THREAD
        if (setup->archipelago && GetTickCount() - start > 6000) crossover_start_in(CROSSOVER_TOOIE);
#endif
        if (crossover_ready() && crossover_take_arrival()) crossover_log("arrived by door");
        if (GetTickCount() - last >= 500) {
            last = GetTickCount(); char t[64]; std::snprintf(t, sizeof t, "%s frames %d", gName, gFrames.load()); crossover_log(t);
        }
    }
#ifdef SEPARATE_GAME_THREAD
    game.join();
#endif
    crossover_log("saved and closed");
    return 0;
}

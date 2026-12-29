// The crossover program: one window, with Ocarina of Time and Banjo-Tooie
// loaded into it as DLLs. Each game runs on its own thread and draws in its own
// child window; only the game being played is shown and running.
#define WIN32_LEAN_AND_MEAN
#ifndef UNICODE
#define UNICODE
#endif
#include <windows.h>

#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <mutex>
#include <string>

#include "crossover_api.h"
#include "shared_save.h"

namespace {

constexpr UINT kSwitchMessage = WM_APP + 1;  // wparam: the game to show
constexpr UINT kAdoptedMessage = WM_APP + 2; // wparam: the game
constexpr UINT kReadyMessage = WM_APP + 3;   // wparam: the game, lparam: ready or not
constexpr UINT kStatusMessage = WM_APP + 4;  // a status text changed
constexpr UINT kStartMessage = WM_APP + 5;   // wparam: the game the seed starts in
constexpr UINT kChosenMessage = WM_APP + 6;  // the title screen is over
constexpr UINT_PTR kKeyTimer = 1;
// A game that takes this long to start is shown as it is: it may be asking
// something, such as for its ROM.
constexpr DWORD kCoverMs = 60000;
// Switching to a game that is running, and how long the screen stays without a word.
constexpr DWORD kQuietMs = 3000;
constexpr DWORD kQuitGraceMs = 5000;

const wchar_t* const kDlls[CROSSOVER_GAMES] = { L"oot.dll", L"tooie.dll" };
const char* const kNames[CROSSOVER_GAMES] = { "oot", "tooie" };
const wchar_t* const kTitles[CROSSOVER_GAMES] = { L"Ocarina of Time", L"Banjo-Tooie" };

HWND g_window = nullptr;
std::atomic<HWND> g_children[CROSSOVER_GAMES] = {};
constexpr int32_t kUndecided = -1;
std::atomic<int32_t> g_active{ CROSSOVER_OOT }; // kUndecided until the seed has said where to start
std::atomic<bool> g_choosing{ false }; // Ocarina shows the title screen, and Tooie hasn't started
std::atomic<bool> g_quitting{ false };
std::atomic<bool> g_ready[CROSSOVER_GAMES] = {};
std::atomic<bool> g_arrival[CROSSOVER_GAMES] = {};
std::atomic<int32_t> g_health{ -1 }; // see set_health in crossover_api.h
std::atomic<bool> g_door_known[CROSSOVER_GAMES] = {}; // its door has been used in this save
std::atomic<bool> g_open[CROSSOVER_GAMES] = {};       // may be played: the door to it works
std::atomic<bool> g_goal_done[CROSSOVER_GAMES] = {};
bool g_seen_ready[CROSSOVER_GAMES] = {};   // since the program started
bool g_needs_setup[CROSSOVER_GAMES] = {};  // its files are missing: it will ask for its ROM
DWORD g_waiting_since = 0;                 // for the covered game
HWND g_cover = nullptr;                    // the "starting" screen
bool g_cover_said = false;                 // it was last drawn with its text
int32_t g_solo = -1;
StartChoice g_choice;
bool g_can_continue = false; // there is a game
CrossoverSetup g_setups[CROSSOVER_GAMES] = {};
std::string g_status[CROSSOVER_GAMES];
std::mutex g_status_mutex;
std::mutex g_owned_mutex;
std::string g_owned[CROSSOVER_GAMES];  // see tell_owned in crossover_api.h
HANDLE g_threads[CROSSOVER_GAMES] = {};
CrossoverHost g_tables[CROSSOVER_GAMES] = {};
CrossoverMain g_mains[CROSSOVER_GAMES] = {};
FILE* g_log = nullptr;
std::mutex g_log_mutex;

void write_log(const char* who, const char* text) {
    std::lock_guard<std::mutex> lock(g_log_mutex);
    if (g_log == nullptr) return;
    SYSTEMTIME t;
    GetLocalTime(&t);
    std::fprintf(g_log, "%02d:%02d:%02d.%03d [%s] %s\n", t.wHour, t.wMinute, t.wSecond, t.wMilliseconds, who, text);
    std::fflush(g_log);
}

void fit(HWND child) {
    RECT r;
    GetClientRect(g_window, &r);
    SetWindowPos(child, nullptr, 0, 0, r.right, r.bottom, SWP_NOZORDER | SWP_NOACTIVATE | SWP_ASYNCWINDOWPOS);
}

// The game on screen: the one being played, unless the other one's files are
// missing, because it has to ask for its ROM before anything else.
int32_t shown_game() {
    if (g_choosing.load()) return CROSSOVER_OOT;
    const int32_t active = g_active.load();
    for (int32_t i = 0; i < CROSSOVER_GAMES; ++i) {
        if (g_needs_setup[i] && !g_seen_ready[i]) return i;
    }
    return active == kUndecided ? CROSSOVER_TOOIE : active; // the one that will say
}

bool covered(int32_t game) {
    if (g_active.load() == kUndecided) return !g_needs_setup[game] || g_seen_ready[game];
    if (g_ready[game].load() || (g_needs_setup[game] && !g_seen_ready[game])) return false;
    std::lock_guard<std::mutex> lock(g_status_mutex);
    return !g_status[game].empty() || GetTickCount() - g_waiting_since < kCoverMs;
}

// Between games that have both been played, the screen is just black, as at any door,
// unless it takes unusually long.
bool cover_says() {
    const int32_t game = shown_game();
    return g_active.load() == kUndecided || !g_seen_ready[game] || GetTickCount() - g_waiting_since > kQuietMs;
}

HFONT screen_font() {
    static const HFONT font = CreateFontW(-MulDiv(13, static_cast<int>(GetDpiForSystem()), 72), 0, 0, 0, FW_NORMAL, FALSE, FALSE, FALSE,
                                          DEFAULT_CHARSET, OUT_DEFAULT_PRECIS, CLIP_DEFAULT_PRECIS, CLEARTYPE_QUALITY, DEFAULT_PITCH,
                                          L"Segoe UI");
    return font;
}

void show_active() {
    const int32_t shown = shown_game();
    const bool cover = covered(shown);
    constexpr UINT flags = SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_ASYNCWINDOWPOS;
    for (int32_t i = 0; i < CROSSOVER_GAMES; ++i) {
        const HWND child = g_children[i].load();
        if (child == nullptr || i == shown) continue;
        // Async: a game's thread may be busy, and the host must not wait on it.
        // A game that is still starting stays visible, below: hidden, it may not draw.
        ShowWindowAsync(child, g_ready[i].load() ? SW_HIDE : SW_SHOWNA);
        SetWindowPos(child, HWND_BOTTOM, 0, 0, 0, 0, flags);
    }
    // The cover first: the games' windows move later, in their own time.
    ShowWindow(g_cover, cover ? SW_SHOWNA : SW_HIDE);
    if (cover) {
        fit(g_cover);
        SetWindowPos(g_cover, HWND_TOP, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE);
        InvalidateRect(g_cover, nullptr, TRUE);
    }
    if (const HWND child = g_children[shown].load()) {
        fit(child);
        ShowWindowAsync(child, SW_SHOWNA);
        SetWindowPos(child, cover ? g_cover : HWND_TOP, 0, 0, 0, 0, flags);
        if (GetForegroundWindow() == g_window) SetFocus(child);
    }
}

void switch_to(int32_t game, bool by_door) {
    if (g_active.load() == game || (g_solo >= 0 && g_solo != game)) return;
    // Before the switch, so that the game finds it when it goes on.
    if (by_door) g_arrival[game].store(true);
    g_active.store(game);
    g_waiting_since = GetTickCount();
    write_log("host", game == CROSSOVER_OOT ? "now playing oot" : "now playing tooie");
    if (g_solo < 0) save_playing(game);
    show_active();
}

void paint_cover(HWND window) {
    PAINTSTRUCT p;
    const HDC dc = BeginPaint(window, &p);
    RECT r;
    GetClientRect(window, &r);
    FillRect(dc, &r, static_cast<HBRUSH>(GetStockObject(BLACK_BRUSH)));
    g_cover_said = cover_says();
    if (!g_cover_said) {
        EndPaint(window, &p);
        return;
    }
    const int32_t game = shown_game();
    std::wstring text = g_active.load() == kUndecided || g_choosing.load() ? L"Loading..." : std::wstring(L"Loading ") + kTitles[game] + L"...";
    {
        std::lock_guard<std::mutex> lock(g_status_mutex);
        if (!g_status[game].empty()) text += L"\n\n" + widen(g_status[game].c_str());
    }
    const HGDIOBJ old = SelectObject(dc, screen_font());
    SetBkMode(dc, TRANSPARENT);
    SetTextColor(dc, RGB(235, 235, 235));
    RECT area{ r.left + 40, r.top + (r.bottom - r.top) * 2 / 5, r.right - 40, r.bottom };
    DrawTextW(dc, text.c_str(), -1, &area, DT_CENTER | DT_WORDBREAK | DT_NOPREFIX);
    SelectObject(dc, old);
    EndPaint(window, &p);
}
LRESULT CALLBACK cover_proc(HWND window, UINT message, WPARAM w, LPARAM l) {
    if (message == WM_PAINT) return paint_cover(window), 0;
    return DefWindowProcW(window, message, w, l);
}

// --- The table the games call ------------------------------------------------

void __cdecl adopt_window(int32_t game, void* handle) {
    const HWND child = static_cast<HWND>(handle);
    ShowWindow(child, SW_HIDE);
    LONG_PTR style = GetWindowLongPtrW(child, GWL_STYLE);
    style &= ~static_cast<LONG_PTR>(WS_OVERLAPPEDWINDOW | WS_POPUP);
    SetWindowLongPtrW(child, GWL_STYLE, style | WS_CHILD | WS_CLIPSIBLINGS);
    SetParent(child, g_window);
    SetWindowPos(child, nullptr, 0, 0, 0, 0, SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE);
    g_children[game].store(child);
    write_log(kNames[game], "window adopted");
    PostMessageW(g_window, kAdoptedMessage, static_cast<WPARAM>(game), 0);
}
int32_t __cdecl is_active(int32_t game) { return g_active.load() == game; }
int32_t __cdecl is_quitting() { return g_quitting.load(); }
void __cdecl use_door(int32_t game) {
    if (g_active.load() != game) return;
    if (!g_open[1 - game].load()) {
        write_log(kNames[game], "door used, but the other game is still locked");
        return;
    }
    write_log(kNames[game], "door used");
    if (!g_door_known[game].exchange(true) && g_solo < 0) save_flag(SaveFlag::DoorKnown, game);
    PostMessageW(g_window, kSwitchMessage, static_cast<WPARAM>(1 - game), 0);
}
void __cdecl set_ready(int32_t game, int32_t ready) {
    g_ready[game].store(ready != 0);
    write_log(kNames[game], ready ? "ready" : "not ready");
    PostMessageW(g_window, kReadyMessage, static_cast<WPARAM>(game), ready);
}
int32_t __cdecl take_arrival(int32_t game) {
    if (g_active.load() != game || !g_arrival[game].exchange(false)) return 0;
    // Until its player has found this game's own door, it begins where it always
    // does: they may not be able to get anywhere from the door yet.
    if (!g_door_known[game].load()) write_log(kNames[game], "door not found yet: staying at the start");
    return g_door_known[game].load();
}
void __cdecl set_status(int32_t game, const char* text) {
    {
        std::lock_guard<std::mutex> lock(g_status_mutex);
        if (g_status[game] == text) return;
        g_status[game] = text;
    }
    if (*text != 0) write_log(kNames[game], text);
    PostMessageW(g_window, kStatusMessage, 0, 0);
}
void __cdecl open_game(int32_t game) {
    if (g_open[game].exchange(true)) return;
    write_log(kNames[game], "open: it can be played from now on");
    if (g_solo < 0) save_flag(SaveFlag::Open, game);
}
void __cdecl start_in(int32_t game) {
    open_game(game);
    PostMessageW(g_window, kStartMessage, static_cast<WPARAM>(game), 0);
}
int32_t __cdecl is_open(int32_t game) { return g_open[game].load(); }
void __cdecl set_health(int32_t game, int32_t left) {
    if (g_active.load() == game) g_health.store(left);
}
int32_t __cdecl health() { return g_health.load(); }
void __cdecl tell_owned(int32_t game, const char* text) {
    std::lock_guard<std::mutex> lock(g_owned_mutex);
    g_owned[game] = text;
}
int32_t __cdecl other_owned(int32_t game, char* out, int32_t size) {
    std::lock_guard<std::mutex> lock(g_owned_mutex);
    const std::string& text = g_owned[1 - game];
    if (size > 0) out[text.copy(out, static_cast<size_t>(size) - 1)] = 0;
    return static_cast<int32_t>(text.size());
}
int32_t __cdecl goal_reached(int32_t game) {
    if (!g_goal_done[game].exchange(true)) {
        write_log(kNames[game], "goal done");
        if (g_solo < 0) save_flag(SaveFlag::GoalDone, game);
    }
    return g_goal_done[1 - game].load();
}
// Without a word to the player: everything that has to be known before Tooie starts.
void take_choice() {
    for (int32_t i = 0; i < CROSSOVER_GAMES; ++i) {
        g_door_known[i].store(load_flag(SaveFlag::DoorKnown, i));
        g_open[i].store(!g_choice.archipelago || load_flag(SaveFlag::Open, i));
        g_goal_done[i].store(load_flag(SaveFlag::GoalDone, i));
        g_setups[i] = { g_can_continue, g_choice.playing, g_choice.new_game, g_choice.archipelago, g_choice.server.c_str(),
                        g_choice.slot.c_str(), g_choice.password.c_str() };
    }
    g_active.store(g_solo >= 0 ? g_solo : g_choice.playing);
    // With a seed, the seed says where to start.
    if (g_solo < 0 && g_choice.playing == kUndecided) g_active.store(kUndecided);
    const char* const playing = g_active.load() == kUndecided ? "the seed's choice" : kNames[g_active.load()];
    write_log("host", (std::string(g_choice.new_game ? "new game" : "continue") + ", playing " + playing +
                       (g_choice.archipelago ? ", with Archipelago" : ", without Archipelago")).c_str());
}
int32_t __cdecl choosing() { return g_choosing.load(); }
// On Ocarina's thread. Nothing else reads the choice until Tooie starts.
int32_t __cdecl choose(const CrossoverChoice* made) {
    if (!g_choosing.load()) return 0;
    StartChoice choice = g_choice;
    choice.new_game = made->new_game != 0;
    choice.server = made->server;
    choice.password = made->password;
    if (choice.new_game) {
        choice.archipelago = made->archipelago != 0;
        choice.slot = made->slot;
        choice.playing = choice.archipelago ? kUndecided : made->start_in >= 0 ? made->start_in : random_game();
    }
    if (!begin(choice)) {
        write_log("host", "the old saves could not be moved");
        return 0;
    }
    g_choice = choice;
    take_choice();
    g_choosing.store(false);
    PostMessageW(g_window, kChosenMessage, 0, 0);
    return 1;
}
void __cdecl game_log(int32_t game, const char* text) { write_log(kNames[game], text); }

DWORD WINAPI game_thread(void* arg) {
    const int32_t game = static_cast<int32_t>(reinterpret_cast<intptr_t>(arg));
    const int code = g_mains[game](&g_tables[game]);
    char text[64];
    std::snprintf(text, sizeof text, "ended with code %d", code);
    write_log(kNames[game], text);
    // Either game ending ends the program.
    PostMessageW(g_window, WM_CLOSE, 0, 0);
    return 0;
}

void start_game(int32_t game) {
    if (g_mains[game] == nullptr || g_threads[game] != nullptr) return;
    // 16 MB of stack, so that a game's main has room to spare off the main thread.
    g_threads[game] = CreateThread(nullptr, 16 << 20, game_thread, reinterpret_cast<void*>(static_cast<intptr_t>(game)),
                                   STACK_SIZE_PARAM_IS_A_RESERVATION, nullptr);
}

LRESULT CALLBACK window_proc(HWND window, UINT message, WPARAM w, LPARAM l) {
    switch (message) {
    case WM_SIZE:
        for (const auto& child : g_children) {
            if (child.load() != nullptr) fit(child.load());
        }
        if (g_cover != nullptr) fit(g_cover);
        return 0;
    case WM_SETFOCUS:
        if (const HWND child = g_children[shown_game()].load()) SetFocus(child);
        return 0;
    case kSwitchMessage:
        switch_to(static_cast<int32_t>(w), true);
        return 0;
    case kReadyMessage:
        if (l != 0) {
            g_seen_ready[w] = true;
            // From here on there is a game to continue.
            if (g_solo < 0 && !g_choosing.load() && g_active.load() != kUndecided) save_started();
        } else {
            g_waiting_since = GetTickCount();
        }
        show_active();
        return 0;
    case kStartMessage:
        if (g_active.load() == kUndecided && w < CROSSOVER_GAMES) {
            switch_to(static_cast<int32_t>(w), false);
            if (g_seen_ready[0] || g_seen_ready[1]) save_started();
        }
        return 0;
    case kChosenMessage:
        g_waiting_since = GetTickCount();
        start_game(CROSSOVER_TOOIE);
        show_active();
        return 0;
    case kStatusMessage:
        show_active();
        return 0;
    case kAdoptedMessage: {
        // The game's window took the focus when it opened, before it moved in here.
        DWORD owner = 0;
        const HWND front = GetForegroundWindow();
        if (front != nullptr) GetWindowThreadProcessId(front, &owner);
        if (front == nullptr || owner == GetCurrentProcessId()) SetForegroundWindow(window);
        show_active();
        return 0;
    }
    case WM_TIMER: {
        // F7 switches by hand, for starting files and for getting unstuck.
        static bool was_down = false;
        const bool down = (GetAsyncKeyState(VK_F7) & 0x8000) != 0 && GetForegroundWindow() == window;
        const int32_t active = g_active.load();
        if (down && !was_down && active != kUndecided && !g_choosing.load() && g_open[1 - active].load()) switch_to(1 - active, false);
        was_down = down;
        if (IsWindowVisible(g_cover)) {
            if (!covered(shown_game())) {
                show_active();
            } else if (cover_says() != g_cover_said) {
                InvalidateRect(g_cover, nullptr, TRUE);
            }
        }
        return 0;
    }
    case WM_CLOSE:
        if (!g_quitting.exchange(true)) {
            for (const auto& child : g_children) {
                if (child.load() != nullptr) PostMessageW(child.load(), WM_CLOSE, 0, 0);
            }
            PostQuitMessage(0);
        }
        return 0;
    default:
        return DefWindowProcW(window, message, w, l);
    }
}

// Gives the games time to save and end, while still answering their windows.
void wait_for_games() {
    const DWORD start = GetTickCount();
    for (;;) {
        HANDLE running[CROSSOVER_GAMES];
        DWORD count = 0;
        for (HANDLE t : g_threads) {
            if (t != nullptr && WaitForSingleObject(t, 0) == WAIT_TIMEOUT) running[count++] = t;
        }
        const DWORD spent = GetTickCount() - start;
        if (count == 0) return;
        if (spent >= kQuitGraceMs) {
            write_log("host", "a game did not end in time");
            return;
        }
        MsgWaitForMultipleObjects(count, running, FALSE, kQuitGraceMs - spent, QS_ALLINPUT);
        MSG m;
        while (PeekMessageW(&m, nullptr, 0, 0, PM_REMOVE)) DispatchMessageW(&m);
    }
}

// Logs where a crash happened, by DLL and offset, and lets it take its course.
LONG CALLBACK log_crash(EXCEPTION_POINTERS* info) {
    static std::atomic<int> logged{ 0 };
    const DWORD code = info->ExceptionRecord->ExceptionCode;
    if ((code != EXCEPTION_ACCESS_VIOLATION && code != EXCEPTION_ILLEGAL_INSTRUCTION && code != EXCEPTION_STACK_OVERFLOW) ||
        logged.fetch_add(1) >= 4) {
        return EXCEPTION_CONTINUE_SEARCH;
    }
    void* frames[24];
    const USHORT count = CaptureStackBackTrace(0, 24, frames, nullptr);
    char text[160];
    std::snprintf(text, sizeof text, "crash 0x%08lX at %p", code, info->ExceptionRecord->ExceptionAddress);
    write_log("host", text);
    for (USHORT i = 0; i < count; ++i) {
        HMODULE module = nullptr;
        char path[MAX_PATH] = "?";
        GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                           static_cast<const char*>(frames[i]), &module);
        if (module != nullptr) GetModuleFileNameA(module, path, MAX_PATH);
        const char* name = std::strrchr(path, '\\');
        std::snprintf(text, sizeof text, "  %.60s+0x%llx", name != nullptr ? name + 1 : path,
                      static_cast<unsigned long long>(static_cast<char*>(frames[i]) - reinterpret_cast<char*>(module)));
        write_log("host", text);
    }
    return EXCEPTION_CONTINUE_SEARCH;
}

int fail(const std::wstring& text) {
    MessageBoxW(nullptr, text.c_str(), L"Crossover", MB_OK | MB_ICONERROR);
    return 1;
}

} // namespace

int WINAPI WinMain(HINSTANCE instance, HINSTANCE, LPSTR, int) {
    // Both games look for their files in the working directory.
    wchar_t path[MAX_PATH];
    GetModuleFileNameW(nullptr, path, MAX_PATH);
    std::wstring folder(path);
    folder.resize(folder.find_last_of(L"\\/"));
    SetCurrentDirectoryW(folder.c_str());
    g_log = _wfopen(L"crossover.log", L"w");
    AddVectoredExceptionHandler(1, log_crash);
    // Each game has its own copy of SDL. By default both read Xbox controllers as
    // raw input, which Windows sends to one window per program: the last to ask
    // takes it from the other. Without it, SDL reads them in ways both can use.
    SetEnvironmentVariableW(L"SDL_JOYSTICK_RAWINPUT", L"0");
    // CROSSOVER_SOLO=0 or 1 runs only that game, to tell whose a problem is.
    const char* const solo_text = std::getenv("CROSSOVER_SOLO");
    if (solo_text != nullptr) g_solo = std::atoi(solo_text);
    SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);

    WNDCLASSW wc{};
    wc.lpfnWndProc = window_proc;
    wc.hInstance = instance;
    wc.hCursor = LoadCursor(nullptr, IDC_ARROW);
    wc.hbrBackground = static_cast<HBRUSH>(GetStockObject(BLACK_BRUSH));
    wc.lpszClassName = L"CrossoverHost";
    RegisterClassW(&wc);
    g_window = CreateWindowW(wc.lpszClassName, L"Ocarina of Time + Banjo-Tooie", WS_OVERLAPPEDWINDOW | WS_CLIPCHILDREN,
                             CW_USEDEFAULT, CW_USEDEFAULT, 1280, 760, nullptr, nullptr, instance, nullptr);
    if (g_window == nullptr) return fail(L"Could not create the window.");
    ShowWindow(g_window, SW_SHOW);

    g_can_continue = open_shared_save(folder, g_choice);
    // CROSSOVER_START=new or continue goes on without the title screen, for tests.
    const char* const start_text = std::getenv("CROSSOVER_START");
    const std::string answer = start_text != nullptr ? start_text : g_solo >= 0 ? "continue" : "";
    if (answer.empty()) {
        g_choosing.store(true);
        g_active.store(CROSSOVER_OOT);
        g_setups[CROSSOVER_OOT] = { g_can_continue, g_choice.playing, 0, g_choice.archipelago, g_choice.server.c_str(),
                                    g_choice.slot.c_str(), g_choice.password.c_str() };
    } else {
        if (answer == "new") {
            g_choice.new_game = true;
            g_choice.archipelago = false;
            g_choice.playing = random_game();
        }
        if (!begin(g_choice)) return fail(L"The old saves could not be moved to the \"Old saves\" folder.");
        take_choice();
    }
    const auto missing = [&](const wchar_t* name) {
        return GetFileAttributesW((folder + L"\\" + name).c_str()) == INVALID_FILE_ATTRIBUTES;
    };
    g_needs_setup[CROSSOVER_OOT] = missing(L"oot.o2r") && missing(L"oot-mq.o2r");
    g_needs_setup[CROSSOVER_TOOIE] = missing(L"bt.n64.us.1.0.z64");
    if (g_solo >= 0) g_needs_setup[1 - g_solo] = false;
    WNDCLASSW cover{};
    cover.lpfnWndProc = cover_proc;
    cover.hInstance = instance;
    cover.hCursor = wc.hCursor;
    cover.lpszClassName = L"CrossoverCover";
    RegisterClassW(&cover);
    g_waiting_since = GetTickCount();
    g_cover = CreateWindowW(cover.lpszClassName, L"", WS_CHILD | WS_CLIPSIBLINGS, 0, 0, 0, 0, g_window, nullptr, instance, nullptr);
    show_active();
    UpdateWindow(g_cover);

    for (int32_t i = 0; i < CROSSOVER_GAMES; ++i) {
        if (g_solo >= 0 && i != g_solo) continue;
        const HMODULE dll = LoadLibraryW((folder + L"\\" + kDlls[i]).c_str());
        if (dll == nullptr) {
            return fail(std::wstring(L"Could not load ") + kDlls[i] + L" (error " + std::to_wstring(GetLastError()) + L").");
        }
        g_mains[i] = reinterpret_cast<CrossoverMain>(reinterpret_cast<void*>(GetProcAddress(dll, "crossover_main")));
        if (g_mains[i] == nullptr) return fail(std::wstring(kDlls[i]) + L" is not a crossover build.");
        g_tables[i] = { CROSSOVER_ABI, i,        adopt_window, is_active, is_quitting, use_door,
                        game_log,      &g_setups[i], set_ready,    take_arrival, start_in, set_status,
                        open_game,     is_open,      goal_reached, set_health,  health,
                        tell_owned,    other_owned, choosing,    choose };
        write_log(kNames[i], "loaded");
        if (i == CROSSOVER_TOOIE && g_choosing.load()) {
            const auto prepare = reinterpret_cast<CrossoverPrepare>(reinterpret_cast<void*>(GetProcAddress(dll, "crossover_prepare")));
            if (prepare != nullptr) prepare();
        }
    }
    start_game(CROSSOVER_OOT);
    if (!g_choosing.load()) start_game(CROSSOVER_TOOIE); // or once the choice is made
    SetTimer(g_window, kKeyTimer, 30, nullptr);

    MSG m;
    while (GetMessageW(&m, nullptr, 0, 0) > 0) {
        TranslateMessage(&m);
        DispatchMessageW(&m);
    }
    wait_for_games();
    write_log("host", "closed");
    // Not a normal return: a game that is stuck must not keep the program alive.
    TerminateProcess(GetCurrentProcess(), 0);
    return 0;
}

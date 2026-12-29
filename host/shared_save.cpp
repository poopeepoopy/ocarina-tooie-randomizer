#define WIN32_LEAN_AND_MEAN
#ifndef UNICODE
#define UNICODE
#endif
#include "shared_save.h"

#include <random>
#include <vector>

namespace {

std::wstring g_folder, g_ini;
// By SaveFlag, then by game.
const wchar_t* const kFlagKeys[][CROSSOVER_GAMES] = { { L"oot_door_known", L"tooie_door_known" },
                                                      { L"oot_open", L"tooie_open" },
                                                      { L"oot_goal_done", L"tooie_goal_done" } };

std::string narrow(const std::wstring& text) {
    const int size = WideCharToMultiByte(CP_UTF8, 0, text.data(), static_cast<int>(text.size()), nullptr, 0, nullptr, nullptr);
    std::string out(static_cast<size_t>(size), '\0');
    WideCharToMultiByte(CP_UTF8, 0, text.data(), static_cast<int>(text.size()), out.data(), size, nullptr, nullptr);
    return out;
}

std::wstring read_value(const wchar_t* key, const wchar_t* fallback) {
    wchar_t text[256];
    GetPrivateProfileStringW(L"crossover", key, fallback, text, 256, g_ini.c_str());
    return text;
}
void write_value(const wchar_t* key, const std::wstring& value) {
    // In quotes, which reading takes off again, so that outer spaces survive.
    WritePrivateProfileStringW(L"crossover", key, (L"\"" + value + L"\"").c_str(), g_ini.c_str());
}

void save_connection(const StartChoice& choice) {
    write_value(L"server", widen(choice.server.c_str()));
    write_value(L"password", widen(choice.password.c_str()));
}

// Moves both games' files to a folder of their own. Nothing is deleted.
bool move_old_saves(const std::wstring& folder) {
    std::vector<std::wstring> found;
    if (GetFileAttributesW((folder + L"\\saves").c_str()) != INVALID_FILE_ATTRIBUTES) found.push_back(L"saves");
    WIN32_FIND_DATAW data;
    const HANDLE search = FindFirstFileW((folder + L"\\Save\\file1.*").c_str(), &data);
    if (search != INVALID_HANDLE_VALUE) {
        do found.push_back(std::wstring(L"Save\\") + data.cFileName);
        while (FindNextFileW(search, &data));
        FindClose(search);
    }
    if (found.empty()) return true;
    SYSTEMTIME t;
    GetLocalTime(&t);
    wchar_t name[64];
    swprintf(name, 64, L"\\Old saves\\%04d-%02d-%02d %02d.%02d.%02d", t.wYear, t.wMonth, t.wDay, t.wHour, t.wMinute, t.wSecond);
    const std::wstring target = folder + name;
    CreateDirectoryW((folder + L"\\Old saves").c_str(), nullptr);
    if (!CreateDirectoryW(target.c_str(), nullptr)) return false;
    for (const std::wstring& file : found) {
        const std::wstring leaf = file.substr(file.find_last_of(L'\\') + 1); // npos + 1 is 0
        if (!MoveFileW((folder + L"\\" + file).c_str(), (target + L"\\" + leaf).c_str())) return false;
    }
    // The setup that these files belonged to.
    CopyFileW(g_ini.c_str(), (target + L"\\crossover-save.ini").c_str(), TRUE);
    return true;
}

} // namespace

int32_t random_game() {
    std::random_device device; // the system's own generator on Windows
    return static_cast<int32_t>(device() & 1U);
}

std::wstring widen(const char* utf8) {
    const int size = MultiByteToWideChar(CP_UTF8, 0, utf8, -1, nullptr, 0);
    std::wstring out(static_cast<size_t>(size > 0 ? size : 1), L'\0');
    MultiByteToWideChar(CP_UTF8, 0, utf8, -1, out.data(), size);
    out.pop_back(); // the terminator
    return out;
}

void save_playing(int32_t game) {
    write_value(L"playing", game == CROSSOVER_OOT ? L"oot" : L"tooie");
}
bool load_flag(SaveFlag flag, int32_t game) {
    return read_value(kFlagKeys[static_cast<int>(flag)][game], L"0") == L"1";
}
void save_flag(SaveFlag flag, int32_t game) {
    write_value(kFlagKeys[static_cast<int>(flag)][game], L"1");
}
void save_started() {
    write_value(L"started", L"1");
}

bool open_shared_save(const std::wstring& folder, StartChoice& last) {
    g_folder = folder;
    g_ini = folder + L"\\crossover-save.ini";
    if (GetFileAttributesW(g_ini.c_str()) == INVALID_FILE_ATTRIBUTES) {
        // Starting with the UTF-16 mark makes Windows keep the file in UTF-16.
        const HANDLE file = CreateFileW(g_ini.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_NEW, FILE_ATTRIBUTE_NORMAL, nullptr);
        DWORD written = 0;
        if (file != INVALID_HANDLE_VALUE) {
            WriteFile(file, L"\xFEFF", 2, &written, nullptr);
            CloseHandle(file);
        }
    }
    last.playing = read_value(L"playing", L"oot") == L"tooie" ? CROSSOVER_TOOIE : CROSSOVER_OOT;
    last.archipelago = read_value(L"archipelago", L"1") == L"1";
    last.server = narrow(read_value(L"server", L"archipelago.gg:38281"));
    last.password = narrow(read_value(L"password", L""));
    last.slot = narrow(read_value(L"slot", L""));
    return read_value(L"started", L"0") == L"1";
}

bool begin(StartChoice& choice) {
    if (choice.new_game) {
        if (!move_old_saves(g_folder)) return false;
        write_value(L"started", L"0");
        for (const auto& keys : kFlagKeys) {
            for (const wchar_t* key : keys) write_value(key, L"0");
        }
        if (choice.playing >= 0) save_playing(choice.playing);
        write_value(L"archipelago", choice.archipelago ? L"1" : L"0");
        write_value(L"slot", widen(choice.slot.c_str()));
    }
    save_connection(choice); // also of the last game: a server's address can change
    return true;
}

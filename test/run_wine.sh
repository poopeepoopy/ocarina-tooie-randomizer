#!/bin/bash
# Builds the host with two stand-in games and drives it under Wine, in a fresh
# temporary folder that it prints and leaves behind.
set -e
here=$(cd "$(dirname "$0")/.." && pwd); out=$(mktemp -d /tmp/crossover-test.XXXXXX); echo "out: $out"
cxx="x86_64-w64-mingw32-g++ -std=c++20 -O1 -Wall -Wextra -static -D_WIN32_WINNT=0x0A00 -I$here/include -I$here/client"
$cxx -mwindows "$here/host/main.cpp" "$here/host/shared_save.cpp" -lgdi32 -o "$out/Crossover.exe"
$cxx -shared '-DGAME_NAME="oot"' -DREADY_MS=3000 '-DCOLOUR=RGB(0,160,0)' "$here/test/fake_game.cpp" "$here/client/crossover_client.cpp" "$here/client/crossover_health.cpp" -o "$out/oot.dll" -lgdi32
$cxx -shared '-DGAME_NAME="tooie"' -DREADY_MS=9000 '-DCOLOUR=RGB(200,120,0)' -DSEPARATE_GAME_THREAD "$here/test/fake_game.cpp" "$here/client/crossover_client.cpp" "$here/client/crossover_health.cpp" -o "$out/tooie.dll" -lgdi32
wine() { env -i HOME="$HOME" PATH="$PATH" DISPLAY=:77 WINEDEBUG=-all WINEPREFIX="${WINEPREFIX:-/tmp/wp2}" timeout 45 /usr/lib/wine/wine64 "$@"; } # a large environment crashes Wine at start
export DISPLAY=:77
Xvfb :77 -screen 0 1400x900x24 >/dev/null 2>&1 & xvfb=$!
trap 'kill $xvfb' EXIT
sleep 1; cd "$out"
# The games need these files to be there, or the host would show them asking for them.
touch oot.o2r bt.n64.us.1.0.z64; mkdir -p Save saves; echo old > Save/file1.sav; echo old > saves/bt.bin
shot() { import -window root "$1.png"; }
find_window() { for _ in $(seq 25); do win=$(xdotool search --name "Ocarina of Time" | head -1); [ -n "$win" ] && break; sleep 1; done; xdotool windowfocus "$win"; sleep 1; }

title() { for _ in $(seq 25); do grep -q "oot. ready" crossover.log && break; sleep 0.3; done; sleep 1; }

# A new game in Ocarina, chosen on its title screen (see fake_game.cpp for the keys).
wine Crossover.exe & app=$!
find_window; title; shot a_title; xdotool key n; sleep 2; shot b_loading
for _ in $(seq 25); do [ "$(grep -c "oot. ready" crossover.log)" -gt 1 ] && break; sleep 0.3; done; sleep 1; shot c_oot
xdotool key d; sleep 1; shot d_tooie_loading
for _ in $(seq 40); do grep -q "tooie. ready" crossover.log && break; sleep 0.3; done; sleep 1; shot e_tooie
xdotool key d; sleep 1; xdotool key d; sleep 1 # to oot and back: both doors known now
xdotool windowsize "$win" 900 600; sleep 1; shot f_resized
wine taskkill /im Crossover.exe >/dev/null 2>&1 || true
code=0; wait $app || code=$?; echo "exit $code"; cat crossover.log
iconv -f utf-16 -t utf-8 crossover-save.ini; find "Old saves" Save saves -type f 2>/dev/null || true

# Continuing: it goes on in Tooie, and F7 is not an arrival by door.
wine Crossover.exe & app=$!
find_window; title; xdotool key c; sleep 1; shot g_continue
for _ in $(seq 60); do grep -q "tooie. ready" crossover.log && break; sleep 0.3; done; sleep 1
xdotool key --delay 100 F7; sleep 2; shot h_oot
wine taskkill /im Crossover.exe >/dev/null 2>&1 || true
wait $app || true; grep -v frames crossover.log

# A new game with a seed: neither game is played until the seed says which.
wine Crossover.exe & app=$!
find_window; title; xdotool key a; sleep 5; shot k_undecided
for _ in $(seq 60); do grep -q "tooie. ready" crossover.log && break; sleep 0.3; done; sleep 1; shot l_tooie
xdotool key d; sleep 1; xdotool key --delay 100 F7; sleep 1; shot m_locked # what opens Ocarina isn't found: still in Tooie
xdotool key g; sleep 0.5; xdotool key s; sleep 0.5; xdotool key d; sleep 1; shot n_oot; xdotool key g; sleep 0.5
wine taskkill /im Crossover.exe >/dev/null 2>&1 || true
wait $app || true; grep -v frames crossover.log; grep -a "oot frames" crossover.log | tail -1

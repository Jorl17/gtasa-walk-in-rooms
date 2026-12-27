/* AppRecipes.RoomLife.asi 1.6.0: music from things in the walk-in rooms, people who live there, and films on a screen, in GTA San Andreas 1.0 US.
 *
 * The settings are in the INI file next to this add-on. build.py writes it from what kit/music.py, kit/film.py and kit/life.py add to the places. */

#include "crowd.h"
#include "errand.h"
#include "film.h"
#include "game.h"
#include "life.h"
#include "music.h"
#include "person.h"
#include "turn.h"
#include "../plugin-log/plugin_log.h"
#include <stdlib.h>
#include <string.h>

#define GAME_PROCESS_CALL 0x53E981u /* in Idle: call CGame::Process */

typedef void(__cdecl *Function)(void);
static Function g_process;
static char g_log[MAX_PATH];

void log_line(const char *format, ...) {
    va_list args;
    va_start(args, format);
    plugin_log_v(g_log, format, args);
    va_end(args);
}

/* One line every 30 seconds: how fast the game runs, and what our part of a frame costs. */
#define REPORT_MS 30000
#define SLOW_MS 33.4
static double now_ms(void) {
    static LARGE_INTEGER frequency;
    LARGE_INTEGER now;
    if (!frequency.QuadPart) QueryPerformanceFrequency(&frequency);
    QueryPerformanceCounter(&now);
    return (double)now.QuadPart * 1000 / (double)frequency.QuadPart;
}

static void count_frame(double start, double ours) {
    static double last, first, longest, all_ours, most_ours;
    static int frames, slow;
    double frame = start - last;
    last = start;
    if (frame > 1000) frames = 0; /* the menu was open, or a save was loaded */
    if (!frames++) {
        first = start;
        longest = all_ours = most_ours = slow = 0;
        return;
    }
    slow += frame > SLOW_MS;
    if (frame > longest) longest = frame;
    all_ours += ours;
    if (ours > most_ours) most_ours = ours;
    if (start - first < REPORT_MS) return;
    const Point *cj = player_position();
    if (cj) log_line("%.0f frames per second, longest frame %.0f ms, %d of %d over 33 ms. Our part %.2f ms, at most %.2f ms. People in our places: %d. CJ at %.0f %.0f %.0f.", (frames - 1) * 1000 / (start - first), longest,
                     slow, frames - 1, all_ours / (frames - 1), most_ours, people_of_places(is_from_home), cj->x, cj->y, cj->z);
    frames = 0;
}

static void process_hook(void) {
    static uint32_t last;
    g_process();
    double start = now_ms();
    uint32_t now = game_time();
    if (now == last) return; /* the menu is open */
    float seconds = (float)(now - last) / 1000;
    last = now;
    update_music(seconds < 0.2f ? seconds : 0.2f);
    update_life();
    update_crowds();
    keep_animations();
    update_films();
    update_turns(seconds < 0.2f ? seconds : 0.2f);
    keep_homes_on_seats();
    keep_guests_on_seats();
    count_frame(start, now_ms() - start);
}

/* Another add-on can have replaced this call before us. We keep its function and call it. */
static Function replace_call(uint8_t *code, Function target) {
    DWORD protection;
    if (code[0] != 0xE8 || !VirtualProtect(code, 5, PAGE_EXECUTE_READWRITE, &protection)) return NULL;
    int32_t *offset = (int32_t *)(void *)(code + 1);
    Function old_target = (Function)(void *)(code + 5 + *offset);
    *offset = (int32_t)((uint8_t *)(void *)target - (code + 5));
    VirtualProtect(code, 5, protection, &protection);
    FlushInstructionCache(GetCurrentProcess(), code, 5);
    return old_target;
}

BOOL WINAPI DllMain(HINSTANCE self, DWORD reason, LPVOID reserved) {
    (void)reserved;
    if (reason != DLL_PROCESS_ATTACH) return TRUE;
    char ini[MAX_PATH];
    DisableThreadLibraryCalls(self);
    DWORD n = GetModuleFileNameA(self, g_log, MAX_PATH);
    char *dot = strrchr(g_log, '.');
    if (!n || n >= MAX_PATH || !dot) return TRUE;
    strcpy(dot, ".ini");
    strcpy(ini, g_log);
    strcpy(dot, ".log");
    srand(GetTickCount());
    read_music(ini);
    read_people_limit(ini);
    read_errands(ini);
    read_life(ini);
    read_crowds(ini);
    read_films(ini);
    read_turns(ini);
    if (music_count() + home_count() + film_count() + turn_count() + crowd_place_count()) g_process = replace_call((uint8_t *)GAME_PROCESS_CALL, process_hook);
    log_line(g_process ? "1.6.0 on, things with music: %d, homes: %d, films: %d, things that turn: %d, places with people: %d." : "1.6.0 off: no settings, or not the game version that we expect. Things with music: %d, homes: %d, films: %d, things that turn: %d, places with people: %d.",
             music_count(), home_count(), film_count(), turn_count(), crowd_place_count());
    return TRUE;
}

/* Measures how long Open San Andreas takes to read an OSAAddon.ini, without the game.
 *
 *     osa_reading.exe <copy of OSAScripts.asi> <OSAScripts.ini or -> <OSAAddon.ini> [AppRecipes.FastSettings.asi]
 *
 * Then it measures the functions that go through all shops, crowds, zones and states in every frame, with CJ far away from all of them.
 * The program starts at the address of the game and has a large empty array, so the variables of the game are in it as zeros. CJ is an
 * empty person.
 *
 * The copy must have a DllMain that only returns (osa_copy.py makes it), so nothing of the game is touched. We call the two functions
 * that read settings, and count the calls to the functions of Windows for INI files. The addresses are those of version 1.0.8.2. */
#include <windows.h>
#include <psapi.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define READ_SECTIONS 0x78930u /* (path, is it an add-on, 0) */
#define READ_MAP 0x80680u      /* (path) */
#define IMPORTED_STRING 0x1110A4u
#define IMPORTED_INT 0x1110A0u
#define IMPORTED_NAMES 0x1110B0u

#define GAME_END 0x1400000u
#define FIND_PLAYER 0x56E210u
#define GAME_TIME 0xB7CB84u

typedef void(__cdecl *Update)(void *player);
static const struct { const char *what; uint32_t at; } EACH_FRAME[] = {{"[Zone.] sellers", 0xDA050}, {"[Shop.]", 0xDB890}, {"[Crowd.]", 0xD7840}, {"[State.]", 0xDC8E0}};
typedef void(__cdecl *ReadSections)(const char *path, int add_on, int unused);
typedef void(__cdecl *ReadMap)(const char *path);
static uint8_t g_game[0x1000000];
static int g_strings, g_ints, g_names;
static DWORD g_most_names;
static DWORD(WINAPI *g_text)(LPCSTR, LPCSTR, LPCSTR, LPSTR, DWORD, LPCSTR); /* what the copy called before */
static UINT(WINAPI *g_number)(LPCSTR, LPCSTR, INT, LPCSTR);

static DWORD WINAPI count_string(LPCSTR a, LPCSTR b, LPCSTR c, LPSTR d, DWORD e, LPCSTR f) { g_strings++; return g_text(a, b, c, d, e, f); }
static UINT WINAPI count_int(LPCSTR a, LPCSTR b, INT c, LPCSTR d) { g_ints++; return g_number(a, b, c, d); }
static DWORD WINAPI count_names(LPSTR a, DWORD b, LPCSTR c) {
    g_names++;
    DWORD n = GetPrivateProfileSectionNamesA(a, b, c);
    if (n > g_most_names) g_most_names = n;
    return n;
}

static void *replace(uint8_t *module, uint32_t at, void *function) {
    DWORD old;
    VirtualProtect(module + at, 4, PAGE_READWRITE, &old);
    void *before = *(void **)(module + at);
    *(void **)(module + at) = function;
    return before;
}

static double seconds(void) {
    LARGE_INTEGER now, each;
    QueryPerformanceCounter(&now);
    QueryPerformanceFrequency(&each);
    return (double)now.QuadPart / (double)each.QuadPart;
}

static SIZE_T memory(void) {
    PROCESS_MEMORY_COUNTERS_EX m = {.cb = sizeof m};
    GetProcessMemoryInfo(GetCurrentProcess(), (PROCESS_MEMORY_COUNTERS *)&m, sizeof m);
    return m.PrivateUsage;
}

static void measure_frames(uint8_t *osa) {
    static uint32_t player[0x200];
    float *at = (float *)&player[1];
    at[0] = at[1] = 20000;
    double all = 0;
    DWORD old;
    /* FindPlayerPed returns CJ. */
    uint8_t *find_player = (uint8_t *)FIND_PLAYER;
    find_player[0] = 0xB8;
    *(uint32_t *)(void *)(find_player + 1) = (uint32_t)player;
    find_player[5] = 0xC3;
    VirtualProtect(find_player, 6, PAGE_EXECUTE_READWRITE, &old);
    for (int i = 0; i < 4; i++) {
        Update update = (Update)(void *)(osa + EACH_FRAME[i].at);
        const int times = 2000;
        double start = seconds();
        for (int k = 0; k < times; k++) {
            *(uint32_t *)GAME_TIME += 16;
            update(player);
        }
        double each = (seconds() - start) / times * 1e6;
        printf("each frame, %s: %.1f us\n", EACH_FRAME[i].what, each);
        all += each;
    }
    printf("each frame, together: %.1f us\n", all);
}

int main(int argc, char **argv) {
    if (argc != 4 && argc != 5) return 2;
    setvbuf(stdout, NULL, _IONBF, 0);
    if ((uint32_t)g_game > 0x560000 || (uint32_t)(g_game + sizeof g_game) < GAME_END) { printf("the array is at another address: %p\n", g_game); return 4; }
    if (argc == 5 && !LoadLibraryA(argv[4])) { printf("cannot load the add-on: %lu\n", GetLastError()); return 3; }
    uint8_t *osa = (uint8_t *)LoadLibraryA(argv[1]);
    if (!osa) { printf("cannot load the copy: %lu\n", GetLastError()); return 3; }
    g_text = replace(osa, IMPORTED_STRING, (void *)count_string);
    g_number = replace(osa, IMPORTED_INT, (void *)count_int);
    replace(osa, IMPORTED_NAMES, (void *)count_names);
    ReadSections read_sections = (ReadSections)(void *)(osa + READ_SECTIONS);
    ReadMap read_map = (ReadMap)(void *)(osa + READ_MAP);
    if (strcmp(argv[2], "-")) {
        double start = seconds();
        read_sections(argv[2], 0, 0);
        read_map(argv[2]);
        printf("its own settings: %.2f s, %d texts, %d numbers\n", seconds() - start, g_strings, g_ints);
        g_strings = g_ints = g_names = 0;
        g_most_names = 0;
    }
    SIZE_T before = memory();
    double start = seconds();
    read_sections(argv[3], 1, 0);
    double middle = seconds();
    read_map(argv[3]);
    double end = seconds();
    printf("sections: %.2f s, [Map]: %.3f s, %d texts, %d numbers, names of sections: %lu bytes, memory %+ld KB\n", middle - start, end - middle, g_strings, g_ints,
           g_most_names, (long)(memory() - before) / 1024);
    if (!strcmp(argv[2], "-")) measure_frames(osa); /* its own settings need more of the game */
    return 0;
}

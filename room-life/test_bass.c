/* Tests our part of the sound with the real BASS and BASS_FX of Live Traffic Radio. It plays on the BASS device "no sound".
 *     test_bass.exe <folder with bass.dll and bass_fx.dll> <folder of the game, for its sounds> */
#include "music.c"
#include "settings.c"
#include "sample.c"
#include "times.c"

static int failed;
static void check(int ok, const char *what) {
    printf("%s  %s\n", ok ? "ok    " : "FAILED", what);
    failed += !ok;
}

/* The world is not used here. */
int32_t results[MOST_RESULTS];
int command(enum Command number, const char *types, ...) { (void)number; (void)types; return 0; }
uint32_t game_time(void) { return 0; }
int game_minute(void) { return 0; }
int in_cutscene(void) { return 0; }
int on_mission(void) { return 0; }
int player_drives(void) { return 0; }
const Point *player_position(void) { return NULL; }
float player_heading(void) { return 0; }
const Point *camera_position(void) { return NULL; }
int radio_volume(void) { return 0; }
int pressed_yes(void) { return 0; }
int pressed_no(void) { return 0; }
void show_help(const char *text) { (void)text; }
uint8_t *thing_of(Pool *pool, uint32_t size, int handle) { (void)pool; (void)size; (void)handle; return NULL; }
Pool *objects(void) { return NULL; }
Point *position_of(uint8_t *thing) { (void)thing; return NULL; }
float heading_of(uint8_t *thing) { (void)thing; return 0; }
float side_of_camera(const Point *at) { (void)at; return 0; }
float distance(const Point *a, const Point *b) { (void)a; (void)b; return 0; }
void log_line(const char *format, ...) { (void)format; }

#define RATE 44100
#define NO_SOUND 0
#define WITH_3D 4
#define ATTRIBUTE_PAN 3
#define FFT_2048 0x80000003u
static HMODULE g_bass;
#undef BASS
#define BASS(type, name) ((type)(void *)GetProcAddress(g_bass, name))
typedef DWORD(WINAPI *GetData)(DWORD, void *, DWORD);

/* The part of the sound above 3 kHz. */
static float high_part(DWORD channel) {
    float bins[1024], high = 0, all = 0;
    for (int k = 0; k < 20; k++) {
        BASS(GetData, "BASS_ChannelGetData")(channel, bins, FFT_2048);
        for (int i = 1; i < 1024; i++) { all += bins[i]; if (i * RATE / 2048 > 3000) high += bins[i]; }
        Sleep(50);
    }
    return high / (all + 1e-9f);
}

/* With the flags that Live Traffic Radio uses. */
static DWORD make_channel(int device, const void *file, DWORD size) {
    if (!BASS(BOOL(WINAPI *)(int, DWORD, DWORD, HWND, void *), "BASS_Init")(device, RATE, WITH_3D, NULL, NULL)) return 0;
    DWORD sample = BASS(DWORD(WINAPI *)(BOOL, const void *, uint64_t, DWORD, DWORD, DWORD), "BASS_SampleLoad")(TRUE, file, 0, size, 30, 0x1A);
    return BASS(DWORD(WINAPI *)(DWORD, DWORD), "BASS_SampleGetChannel")(sample, 3);
}

int main(int argc, char **argv) {
    static struct { char riff[4]; int size; char wave[8]; int format; short kind, channels; int rate, bytes; short block, bits; char data[4]; int length; short sound[RATE * 2]; } file =
        {{'R', 'I', 'F', 'F'}, sizeof file - 8, {'W', 'A', 'V', 'E', 'f', 'm', 't', ' '}, 16, 1, 1, RATE, RATE * 2, 2, 16, {'d', 'a', 't', 'a'}, RATE * 4, {0}};
    char path[MAX_PATH];
    if (argc < 3) return 2;
    for (int i = 0; i < RATE * 2; i++) file.sound[i] = (short)((rand() & 0x3FFF) - 0x2000);
    snprintf(path, sizeof path, "%s\\bass.dll", argv[1]);
    g_bass = LoadLibraryA(path);
    snprintf(path, sizeof path, "%s\\bass_fx.dll", argv[1]);
    check(g_bass && LoadLibraryA(path), "the libraries load");
    if (!g_bass) return 1;
    DWORD channel = make_channel(NO_SOUND, &file, sizeof file);
    check(channel != 0, "a channel like those of Live Traffic Radio");
    static SetEffect effect;
    static SetEffectParameters parameters;
    effect = BASS(SetEffect, "BASS_ChannelSetFX");
    parameters = BASS(SetEffectParameters, "BASS_FXSetParameters");
    g_set_effect = &effect;
    g_set_parameters = &parameters;
    g_set_attribute = BASS(SetAttribute, "BASS_ChannelSetAttribute");
    g_set_position = BASS(SetPosition, "BASS_ChannelSet3DPosition");
    g_sources = new_list(1, sizeof *g_sources);
    g_sources[g_source_count++] = (Source){.sound_at = {3, 4, 5}, .playing = 1, .gain = 0.25f, .cutoff = OPEN_CUTOFF};
    Source *s = &g_sources[0];
    check(!our_set_position(channel, &(Point){3, 5, 4}, NULL, NULL) && s->channel == channel, "BASS ignores the position, and the channel is ours");
    check(s->filter != 0, "BASS accepts the filter");
    float volume = 0, side = 0;
    our_set_attribute(channel, ATTRIBUTE_VOLUME, 0.9f);
    BASS(BOOL(WINAPI *)(DWORD, DWORD, float *), "BASS_ChannelGetAttribute")(channel, ATTRIBUTE_VOLUME, &volume);
    check(fabsf(volume - 0.25f) < 0.001f, "the volume is ours");
    our_set_attribute(channel, ATTRIBUTE_PAN, -0.5f);
    BASS(BOOL(WINAPI *)(DWORD, DWORD, float *), "BASS_ChannelGetAttribute")(channel, ATTRIBUTE_PAN, &side);
    check(side == -0.5f, "the side, left or right, is that of the mod");
    BASS(BOOL(WINAPI *)(DWORD, BOOL), "BASS_ChannelPlay")(channel, TRUE);
    float open = high_part(channel);
    s->cutoff = WALL_CUTOFF;
    set_filter(s);
    Sleep(600);
    float wall = high_part(channel);
    printf("        above 3 kHz: %.2f in the room, %.2f behind a wall\n", open, wall);
    check(open > 0.5f && wall < open / 3, "the filter takes the high tones away");

    /* The saw: a sound from the files of the game. */
    SetCurrentDirectoryA(argv[2]);
    DWORD saw = start_sample(g_bass, 36, 1, 0.75f);
    float rate = 0;
    check(saw != 0 && !start_sample(g_bass, 36, 399, 1), "a sound of the game plays, and one that does not exist does not");
    BASS(BOOL(WINAPI *)(DWORD, DWORD, float *), "BASS_ChannelGetAttribute")(saw, FREQUENCY, &rate);
    check(rate == 13500, "with a lower pitch");
    check(effect(saw, EFFECT_FILTER, -5) != 0, "the filter works on it too");
    for (int i = 0; i < 180; i++) { set_sample(g_bass, saw, 0.4f, 0.2f); Sleep(16); }
    BASS(BOOL(WINAPI *)(DWORD, DWORD, float *), "BASS_ChannelGetAttribute")(saw, ATTRIBUTE_VOLUME, &volume);
    check(BASS(DWORD(WINAPI *)(DWORD), "BASS_ChannelIsActive")(saw) == 1 && volume > 0.37f, "after 3 s it still runs: it repeats");
    Sleep(1300);
    BASS(BOOL(WINAPI *)(DWORD, DWORD, float *), "BASS_ChannelGetAttribute")(saw, ATTRIBUTE_VOLUME, &volume);
    check(volume < 0.01f, "without new frames it fades away");
    stop_sample(g_bass, saw);
    check(!BASS(DWORD(WINAPI *)(DWORD), "BASS_ChannelIsActive")(saw), "and it can be stopped");
    printf("%d failed\n", failed);
    return failed != 0;
}

/* Music from a thing in a room: a radio, a stereo, a television.
 *
 * Live Traffic Radio plays the stations of the game from cars, people and objects, each station at the same point for everybody. We give
 * it an invisible object at the place of the thing. The mod plays it from the left or the right, as the camera looks. We set how loud and how
 * muffled it is: we replace BASS_ChannelSetAttribute and BASS_ChannelSet3DPosition in its import table, and recognise our channels by
 * their position. Its channels are not 3D channels for BASS, which ignores their position, so nothing else changes the volume. */

#include "music.h"
#include "game.h"
#include "sample.h"
#include "settings.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MOST_DOORS 4
#define FULL_VOLUME 1.5f    /* metres around the thing without a change of the volume */
#define THROUGH_WALL 0.13f  /* what is left of the volume behind a wall */
#define WALL_CUTOFF 450.0f  /* Hz */
#define OPEN_CUTOFF 16000.0f
#define OPEN_ANGLE 60.0f    /* a door is completely open for the sound at this angle */
#define ON_A_MISSION 0.4f   /* so that people are easy to understand */
#define UNDER_HEADPHONES 0.12f /* what is left of all other music while CJ wears headphones */
#define FADE_SECONDS 0.4f
#define FORGET_MS 3000      /* a thing that nobody hears for this time gives its station back */
#define REACH_OUT 1.4f      /* metres from CJ to a thing that he can use */
#define SOUND_MODEL 1650    /* a small model of the game. Nobody sees or touches it. */
#define FIRST_STATION 1
#define FAR_FRAMES 32       /* we look at a thing that nobody can hear once in this number of frames, for its hours */
#define LAST_STATION 11     /* the numbers of Live Traffic Radio, without the player's own files */

/* BASS and BASS_FX */
#define ATTRIBUTE_VOLUME 2
#define EFFECT_FILTER 0x10013
typedef struct { int kind; float centre, gain, bandwidth, q, s; int channel; } Filter; /* kind 0: low pass */
typedef BOOL(WINAPI *SetAttribute)(DWORD channel, DWORD attribute, float value);
typedef BOOL(WINAPI *SetPosition)(DWORD channel, const Point *at, const Point *direction, const Point *speed);
typedef DWORD(WINAPI *SetEffect)(DWORD channel, DWORD kind, int priority);
typedef BOOL(WINAPI *SetEffectParameters)(DWORD effect, const void *parameters);
static SetAttribute g_set_attribute;
static SetPosition g_set_position;
static SetEffect *g_set_effect;
static SetEffectParameters *g_set_parameters;

typedef uint8_t(__cdecl *SetStation)(void *thing, int station, int overwrite);
typedef uint8_t(__cdecl *OfThing)(void *thing);
static SetStation g_set_station;
static OfThing g_remove_radio, g_has_radio;
static HMODULE g_bass; /* the one that Live Traffic Radio uses. It has started the sound device. */

typedef struct { int model; Point at; float closed; } Door; /* model 0: an opening without a door */
typedef struct { float x, y, cosine, sine, wide, deep, low, high; } Room;
typedef struct {
    char name[40], thing[24];
    Point at;        /* the thing, where CJ switches it */
    Point sound_at;  /* where the music comes from, for example the middle between two loudspeakers */
    int headphones;  /* only CJ hears it, while he stands before the thing */
    int station;
    int bank, sound; /* a sound of the game that repeats, in the place of a station: a machine. CJ cannot switch it. bank 0: none */
    float speed;
    Times times;
    float volume, reach;
    Room room;
    Door doors[MOST_DOORS];
    int door_count;
    int on, scheduled, explained;
    int object;      /* the handle of our object, 0 without one */
    int playing;     /* Live Traffic Radio has the object */
    DWORD channel, filter;
    float gain, cutoff, cutoff_set;
    uint32_t heard;  /* when somebody could hear it last */
} Source;
static Source *g_sources;
static int g_source_count;
static float g_volume = 1;

int music_count(void) { return g_source_count; }

/* The thing with this channel of Live Traffic Radio. */
static Source *source_of(DWORD channel) {
    for (int i = 0; i < g_source_count; i++)
        if (g_sources[i].playing && !g_sources[i].bank && g_sources[i].channel == channel) return &g_sources[i];
    return NULL;
}

static void set_filter(Source *s) {
    Filter filter = {.centre = s->cutoff, .q = 0.7f, .channel = -1};
    if (s->filter) (*g_set_parameters)(s->filter, &filter);
    s->cutoff_set = s->cutoff;
}

static BOOL WINAPI our_set_attribute(DWORD channel, DWORD attribute, float value) {
    const Source *s = attribute == ATTRIBUTE_VOLUME ? source_of(channel) : NULL;
    return g_set_attribute(channel, attribute, s ? s->gain : value);
}

/* Live Traffic Radio writes a position as x, z, y. Every song has a new channel. */
static BOOL WINAPI our_set_position(DWORD channel, const Point *at, const Point *direction, const Point *speed) {
    for (int i = 0; at && i < g_source_count; i++) {
        Source *s = &g_sources[i];
        if (!s->playing || s->bank || s->channel == channel || fabsf(at->x - s->sound_at.x) > 0.02f || fabsf(at->z - s->sound_at.y) > 0.02f || fabsf(at->y - s->sound_at.z) > 0.02f) continue;
        s->channel = channel;
        s->filter = (*g_set_effect)(channel, EFFECT_FILTER, -5);
        set_filter(s);
        g_set_attribute(channel, ATTRIBUTE_VOLUME, s->gain);
        break;
    }
    return g_set_position(channel, at, direction, speed);
}

/* The place in the import table of a module that has the address of a function of bass.dll, or NULL. */
static void **import_of(HMODULE module, const char *function) {
    uint8_t *base = (uint8_t *)module;
    const IMAGE_NT_HEADERS32 *nt = (const IMAGE_NT_HEADERS32 *)(base + ((const IMAGE_DOS_HEADER *)base)->e_lfanew);
    const IMAGE_IMPORT_DESCRIPTOR *d = (const IMAGE_IMPORT_DESCRIPTOR *)(base + nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress);
    for (; d->Name; d++) {
        if (_stricmp((const char *)(base + d->Name), "bass.dll")) continue;
        const IMAGE_THUNK_DATA32 *names = (const IMAGE_THUNK_DATA32 *)(base + d->OriginalFirstThunk);
        for (int i = 0; names[i].u1.AddressOfData; i++)
            if (!(names[i].u1.Ordinal & IMAGE_ORDINAL_FLAG32) && !strcmp((const char *)((const IMAGE_IMPORT_BY_NAME *)(base + names[i].u1.AddressOfData))->Name, function))
                return (void **)(base + d->FirstThunk) + i;
    }
    return NULL;
}

/* Other add-ons can have put their own functions in the import table, so we take the first function that belongs to the library itself. */
static HMODULE library_of(HMODULE module) {
    static const char *const functions[] = {"BASS_SampleGetChannel", "BASS_ChannelPlay", "BASS_ChannelGetAttribute", "BASS_SampleFree", "BASS_SampleLoad"};
    for (int i = 0; i < (int)(sizeof functions / sizeof *functions); i++) {
        void **place = import_of(module, functions[i]);
        HMODULE library = NULL;
        if (place && GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT, (LPCSTR)*place, &library)
            && (void *)GetProcAddress(library, functions[i]) == *place) return library;
    }
    return NULL;
}

static int replace(void **place, void *function) {
    DWORD old;
    if (!VirtualProtect(place, sizeof *place, PAGE_READWRITE, &old)) return 0;
    *place = function;
    VirtualProtect(place, sizeof *place, old, &old);
    return 1;
}

/* Mods load in any order, so we look for Live Traffic Radio when the first thing should play. */
static int connect_radio(void) {
    static enum { NOT_TRIED, CONNECTED, IMPOSSIBLE } state;
    if (state != NOT_TRIED) return state == CONNECTED;
    state = IMPOSSIBLE;
    HMODULE radio = GetModuleHandleA("LiveTrafficRadio.SA.asi");
    if (!radio) {
        log_line("Live Traffic Radio is not installed, so there is no music in rooms.");
        return 0;
    }
    void **attribute = import_of(radio, "BASS_ChannelSetAttribute"), **position = import_of(radio, "BASS_ChannelSet3DPosition");
    g_set_effect = (SetEffect *)import_of(radio, "BASS_ChannelSetFX");
    g_set_parameters = (SetEffectParameters *)import_of(radio, "BASS_FXSetParameters");
    g_set_station = (SetStation)(void *)GetProcAddress(radio, "LTR_SetEntityStation");
    g_remove_radio = (OfThing)(void *)GetProcAddress(radio, "LTR_RemoveEntityRadio");
    g_has_radio = (OfThing)(void *)GetProcAddress(radio, "LTR_HasEntityRadio");
    if (!attribute || !position || !g_set_effect || !g_set_parameters || !g_set_station || !g_remove_radio || !g_has_radio) {
        log_line("Live Traffic Radio is another version, so there is no music in rooms.");
        return 0;
    }
    g_bass = library_of(radio);
    if (!g_bass) log_line("We did not find the sound library of Live Traffic Radio, so machines are silent.");
    g_set_attribute = (SetAttribute)*attribute;
    g_set_position = (SetPosition)*position;
    if (!replace(attribute, (void *)our_set_attribute) || !replace(position, (void *)our_set_position)) return 0;
    state = CONNECTED;
    return 1;
}

static int in_room(const Room *r, const Point *p) {
    float x = p->x - r->x, y = p->y - r->y, along = x * r->cosine + y * r->sine, across = y * r->cosine - x * r->sine;
    return fabsf(along) < r->wide && fabsf(across) < r->deep && p->z > r->low && p->z < r->high;
}

static float with_distance(const Source *s, float metres) {
    if (metres <= FULL_VOLUME) return 1;
    if (metres >= s->reach) return 0;
    float rest = (s->reach - metres) / (s->reach - FULL_VOLUME);
    return rest * rest;
}

/* How far a door is open, 0 to 1. A door that is not loaded counts as shut. */
static float open_part(const Door *door) {
    Pool *pool = objects();
    if (!door->model) return 1;
    for (int i = 0; pool && i < pool->size; i++) {
        uint8_t *thing = pool->things + (uint32_t)i * OBJECT_SIZE;
        if (pool->flags[i] & 0x80 || *(int16_t *)(thing + MODEL_AT) != door->model || distance(position_of(thing), &door->at) > 0.5f) continue;
        float turned = fabsf(remainderf(heading_of(thing) - door->closed, 360));
        return turned < OPEN_ANGLE ? turned / OPEN_ANGLE : 1;
    }
    return 0;
}

/* How loud the thing is for the player, 0 to 1, and which high tones are left. */
static float heard(const Source *s, float *cutoff) {
    const Point *ears = camera_position(), *cj = player_position();
    if (in_room(&s->room, cj)) {
        *cutoff = OPEN_CUTOFF;
        return with_distance(s, distance(ears, &s->sound_at));
    }
    float wall = THROUGH_WALL * with_distance(s, distance(ears, &s->sound_at)), open = 0;
    for (int i = 0; i < s->door_count; i++) {
        const Door *door = &s->doors[i];
        const Point middle = {door->at.x, door->at.y, door->at.z + 1}; /* the point of a door is at the floor */
        float way = with_distance(s, distance(ears, &middle) + distance(&middle, &s->sound_at));
        if (way > 0) open = fmaxf(open, way * open_part(door));
    }
    *cutoff = wall + open > 0 ? WALL_CUTOFF * powf(OPEN_CUTOFF / WALL_CUTOFF, open / (wall + open)) : WALL_CUTOFF;
    return fmaxf(wall, open);
}

static float heard_in_headphones(int cj_wears_them, float *cutoff) {
    *cutoff = OPEN_CUTOFF;
    return (float)cj_wears_them;
}

static void stop(Source *s) {
    if (s->bank && s->channel) stop_sample(g_bass, s->channel);
    uint8_t *object = thing_of(objects(), OBJECT_SIZE, s->object);
    if (s->playing && object) g_remove_radio(object);
    if (object) command(DELETE_OBJECT, "i", s->object);
    s->object = s->playing = 0;
    s->channel = s->filter = 0;
    s->gain = 0;
}

static void start(Source *s) {
    if (!connect_radio()) return;
    if (s->bank) {
        s->channel = g_bass ? start_sample(g_bass, s->bank, s->sound, s->speed) : 0;
        if (!s->channel) {
            log_line("%s: the sound of the %s does not play.", s->name, s->thing);
            s->on = 0;
            return;
        }
        s->filter = (*g_set_effect)(s->channel, EFFECT_FILTER, -5);
        set_filter(s);
        s->playing = 1;
        log_line("%s: the %s runs.", s->name, s->thing);
        return;
    }
    if (!command(HAS_MODEL_LOADED, "i", SOUND_MODEL)) {
        command(REQUEST_MODEL, "i", SOUND_MODEL);
        return;
    }
    command(CREATE_OBJECT, "ifff", SOUND_MODEL, (double)s->sound_at.x, (double)s->sound_at.y, (double)s->sound_at.z);
    s->object = created_handle(objects(), DELETE_OBJECT);
    command(RELEASE_MODEL, "i", SOUND_MODEL);
    uint8_t *object = thing_of(objects(), OBJECT_SIZE, s->object);
    if (!object) { s->object = 0; return; }
    command(SET_OBJECT_COLLISION, "ii", s->object, 0);
    *(uint32_t *)(object + FLAGS_AT) &= ~IS_VISIBLE;
    *(object + OBJECT_KIND_AT) = KIND_NOT_SAVED;
    *position_of(object) = s->sound_at;
    s->playing = 1; /* before the call, so that we recognise the channel */
    s->playing = g_set_station(object, s->station, 1) != 0;
    log_line("%s: the %s plays station %d%s.", s->name, s->thing, s->station, s->playing ? "" : ", but Live Traffic Radio did not accept it");
}

/* CJ stands before the thing and looks at it. */
static int is_before(const Source *s) {
    const Point *cj = player_position();
    float x = s->at.x - cj->x, y = s->at.y - cj->y;
    if (x * x + y * y >= REACH_OUT * REACH_OUT || fabsf(s->at.z - cj->z) >= 1.5f || player_drives()) return 0;
    return fabsf(remainderf(atan2f(-x, y) * 57.29578f - player_heading(), 360)) < 60;
}

/* Two things can be next to each other, for example two pairs of headphones. CJ uses the closest one. */
static const Source *thing_before_cj(void) {
    const Source *best = NULL;
    for (int i = 0; i < g_source_count; i++)
        if (!g_sources[i].bank && is_before(&g_sources[i]) && (!best || distance(player_position(), &g_sources[i].at) < distance(player_position(), &best->at))) best = &g_sources[i];
    return best;
}

/* Switch the thing before CJ on or off, or to the next station. */
static void use(Source *s, int before) {
    if (!before) {
        if (distance(player_position(), &s->at) > REACH_OUT * 2) s->explained = 0;
        return;
    }
    if (!s->explained) {
        char text[200];
        s->explained = 1;
        if (s->on) snprintf(text, sizeof text, "Press ~k~~CONVERSATION_YES~ for another station, or ~k~~CONVERSATION_NO~ to switch off the %s.", s->thing);
        else snprintf(text, sizeof text, "Press ~k~~CONVERSATION_YES~ to switch on the %s.", s->thing);
        show_help(text);
    }
    if (pressed_no() && s->on) s->on = 0;
    else if (pressed_yes()) {
        if (s->on) {
            s->station = s->station == LAST_STATION ? FIRST_STATION : s->station + 1;
            uint8_t *object = thing_of(objects(), OBJECT_SIZE, s->object);
            if (s->playing && object) g_set_station(object, s->station, 1);
        }
        s->on = 1;
    } else return;
    log_line("%s: CJ switched the %s %s, station %d.", s->name, s->thing, s->on ? "on" : "off", s->station);
}

static void update(Source *s, float seconds, const Source *before) {
    int scheduled = in_times(&s->times);
    if (scheduled != s->scheduled) s->on = s->scheduled = scheduled;
    uint8_t *object = s->object ? thing_of(objects(), OBJECT_SIZE, s->object) : NULL;
    if (s->object && (!object || (s->playing && !g_has_radio(object)))) stop(s); /* for example, another save was loaded */
    float cutoff = WALL_CUTOFF, goal = 0;
    if (!s->bank) use(s, s == before);
    if (s->on && !player_drives() && !in_cutscene()) goal = (s->headphones ? heard_in_headphones(s == before, &cutoff) : heard(s, &cutoff)) * s->volume * g_volume * (float)radio_volume() / 64;
    if (on_mission()) goal *= ON_A_MISSION;
    if (!s->headphones && before && before->headphones && before->on) goal *= UNDER_HEADPHONES;
    if (goal > 0.002f) {
        s->heard = game_time();
        if (!s->playing) {
            s->cutoff = cutoff;
            if (!s->object) start(s);
        }
    } else if (s->playing && s->gain < 0.002f && game_time() - s->heard > FORGET_MS) stop(s);
    if (!s->playing) return;
    float part = fminf(seconds / FADE_SECONDS, 1);
    s->gain += (goal - s->gain) * part;
    if (goal > 0.002f) s->cutoff *= powf(cutoff / s->cutoff, part);
    if (fabsf(s->cutoff / s->cutoff_set - 1) > 0.04f) set_filter(s);
    if (s->bank) set_sample(g_bass, s->channel, s->gain, 0.7f * side_of_camera(&s->sound_at));
}

static int is_far(const Source *s) {
    return !s->playing && !s->object && distance(camera_position(), &s->sound_at) > s->reach && distance(player_position(), &s->at) > REACH_OUT * 2;
}

void update_music(float seconds) {
    static int frame;
    if (!player_position()) return;
    const Source *before = thing_before_cj();
    frame++;
    for (int i = 0; i < g_source_count; i++)
        if ((i + frame) % FAR_FRAMES == 0 || !is_far(&g_sources[i])) update(&g_sources[i], seconds, before);
}

static int read_room(const char *line, Room *r) {
    float degrees;
    if (sscanf(line, "%f , %f , %f , %f , %f , %f , %f", &r->x, &r->y, &degrees, &r->wide, &r->deep, &r->low, &r->high) != 7) return 0;
    r->cosine = cosf(degrees * 0.0174532925f);
    r->sine = sinf(degrees * 0.0174532925f);
    return 1;
}

void read_music(const char *path) {
    char section[16], key[16], line[160];
    read_setting("General", "MusicVolume", "1", line, sizeof line, path);
    g_volume = (float)atof(line);
    if (!read_number("General", "Music", 1, path)) return;
    int last = last_section(path, "Music");
    g_source_count = 0;
    g_sources = new_list(last, sizeof *g_sources);
    for (int i = 1; i <= last; i++) {
        Source s = {.station = 0, .scheduled = -1, .cutoff = WALL_CUTOFF, .cutoff_set = WALL_CUTOFF};
        snprintf(section, sizeof section, "Music%d", i);
        if (!read_setting(section, "Point", "", line, sizeof line, path)) continue;
        int ok = sscanf(line, "%f , %f , %f", &s.at.x, &s.at.y, &s.at.z) == 3;
        s.sound_at = s.at;
        if (read_setting(section, "Sound", "", line, sizeof line, path)) ok &= sscanf(line, "%f , %f , %f", &s.sound_at.x, &s.sound_at.y, &s.sound_at.z) == 3;
        s.headphones = read_number(section, "Headphones", 0, path);
        read_setting(section, "Name", section, s.name, sizeof s.name, path);
        read_setting(section, "Thing", "radio", s.thing, sizeof s.thing, path);
        s.station = read_number(section, "Station", 0, path);
        read_setting(section, "Hours", "", line, sizeof line, path);
        ok &= read_times(line, &s.times);
        s.speed = 1;
        if (read_setting(section, "Sample", "", line, sizeof line, path)) ok &= sscanf(line, "%d , %d , %f", &s.bank, &s.sound, &s.speed) == 3 && s.bank > 0;
        read_setting(section, "Volume", "0.5", line, sizeof line, path);
        s.volume = (float)atof(line);
        read_setting(section, "Reach", "14", line, sizeof line, path);
        s.reach = (float)atof(line);
        read_setting(section, "Room", "", line, sizeof line, path);
        ok &= read_room(line, &s.room);
        for (int d = 1; d <= MOST_DOORS; d++) {
            Door *door = &s.doors[s.door_count];
            snprintf(key, sizeof key, "Door%d", d);
            if (read_setting(section, key, "", line, sizeof line, path) &&
                sscanf(line, "%d , %f , %f , %f , %f", &door->model, &door->at.x, &door->at.y, &door->at.z, &door->closed) == 5) s.door_count++;
        }
        if (!ok || (!s.bank && (s.station < FIRST_STATION || s.station > LAST_STATION)) || s.reach <= FULL_VOLUME) log_line("We cannot read [%s].", section);
        else g_sources[g_source_count++] = s;
    }
}

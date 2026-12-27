#include "game.h"
#include <math.h>
#include <stdarg.h>
#include <stddef.h>
#include <string.h>

#ifndef GAME_AT /* for the test that runs the commands of the real game */
#define GAME_AT(address) ((void *)(uintptr_t)(address))
#endif

typedef struct { /* CRunningScript */
    void *next, *previous;
    char name[8];
    uint8_t *base, *ip;
    uint8_t stack[0x24];
    int32_t locals[34];
    uint8_t active, condition;
    uint8_t rest[0x16], is_mission, more[3];
} Script;
_Static_assert(offsetof(Script, locals) == 0x3C && offsetof(Script, condition) == 0xC5 && offsetof(Script, is_mission) == 0xDC && sizeof(Script) == 0xE0, "a script in the game");

enum { WHOLE = 1, GLOBAL = 2, LOCAL = 3, REAL = 6, LETTERS = 14 }; /* types of arguments in a compiled script */
#define PLAYER_CHAR 12 /* the global variable with the character of the player */
#define ON_MISSION 1636
#define BRIGHTNESS_AT 0x12C /* in a person */
#define FLOOR_LIGHT_AT 0x25  /* in what the game says about a point of the floor: 4 bits for the day and 4 for the night */

int32_t results[MOST_RESULTS];

static uint8_t *put(uint8_t *at, uint8_t type, const void *value, size_t size) {
    *at++ = type;
    memcpy(at, value, size);
    return at + size;
}

static int result_count(enum Command number) {
    switch (number) {
    case GET_TIME_OF_DAY: return 2;
    case CREATE_CHAR: case CREATE_RANDOM_CHAR: case CREATE_OBJECT: case GET_CHAR_HEALTH: case GET_SCRIPT_TASK_STATUS: return 1;
    default: return 0;
    }
}

int command(enum Command number, const char *types, ...) {
    static uint8_t code[256];
    /* Always at the same address, because the game remembers by the address of a script who asked for a model or an animation file. */
    static Script script;
    script = (Script){.name = "RMLIFE", .base = code, .ip = code};
    uint8_t *at = code + 2;
    va_list args;
    memcpy(code, &(uint16_t){(uint16_t)number}, 2);
    va_start(args, types);
    for (const char *t = types; *t; t++) {
        if (*t == 'i') at = put(at, WHOLE, &(int32_t){va_arg(args, int)}, 4);
        else if (*t == 'f') at = put(at, REAL, &(float){(float)va_arg(args, double)}, 4);
        else if (*t == 'p') at = put(at, GLOBAL, &(uint16_t){PLAYER_CHAR}, 2);
        else {
            const char *text = va_arg(args, const char *);
            uint8_t length = (uint8_t)strnlen(text, 40);
            *at++ = LETTERS;
            at = put(at, length, text, length);
        }
    }
    va_end(args);
    for (int i = 0; i < result_count(number); i++) at = put(at, LOCAL, &(uint16_t){(uint16_t)i}, 2);
    ((void(__thiscall *)(Script *))GAME_AT(0x469EB0))(&script); /* CRunningScript::ProcessOneCommand */
    memcpy(results, script.locals, sizeof results);
    return script.condition;
}

uint32_t game_time(void) { return *(volatile uint32_t *)GAME_AT(0xB7CB84); }
int game_minute(void) { return *(uint8_t *)GAME_AT(0xB70153) * 60 + *(uint8_t *)GAME_AT(0xB70152); }
int day_of_week(void) { return *(uint8_t *)GAME_AT(0xB7014E); }
int in_cutscene(void) { return *(volatile int *)GAME_AT(0xB5F84C) || *(volatile uint8_t *)GAME_AT(0xB5F851); }
int radio_volume(void) { return *(int8_t *)GAME_AT(0xBA6798); }
Pool *people(void) { return *(Pool **)GAME_AT(0xB74490); }
Pool *objects(void) { return *(Pool **)GAME_AT(0xB7449C); }

int on_mission(void) {
    /* We read the place of the variables from the code, because a limit adjuster can move them. */
    const uint8_t *space = *(uint8_t **)GAME_AT(0x468D5E);
    return space && *(const int32_t *)(space + ON_MISSION);
}

void set_script_variable(const char *script, int variable, int value) {
    for (Script *s = *(Script **)GAME_AT(0xA8B42C); s; s = s->next)
        if (!_strnicmp(s->name, script, sizeof s->name)) s->locals[variable] = value;
}

int mission_runs(const char *script) {
    for (const Script *s = *(Script **)GAME_AT(0xA8B42C); s; s = s->next)
        if (s->is_mission && !_strnicmp(s->name, script, sizeof s->name)) return 1;
    return 0;
}

static uint8_t *player(void) { return *(uint8_t **)GAME_AT(0xB7CD98); }
int player_drives(void) { return player() && *(uint32_t *)(player() + 0x46C) & 0x100; }
const Point *player_position(void) { return player() ? position_of(player()) : NULL; }
float player_heading(void) { return heading_of(player()); }
const Point *camera_position(void) { return (const Point *)GAME_AT(0xB6F9CC); }

float side_of_camera(const Point *at) {
    const float *matrix = *(const float **)GAME_AT(0xB6F03C);
    const Point *from = camera_position();
    float x = at->x - from->x, y = at->y - from->y, away = sqrtf(x * x + y * y);
    return matrix && away > 0.3f ? (x * matrix[0] + y * matrix[1]) / away : 0;
}

Point *position_of(uint8_t *thing) {
    uint8_t *matrix = *(uint8_t **)(thing + 0x14);
    return (Point *)(matrix ? matrix + 0x30 : thing + 4);
}

void put_exactly(uint8_t *thing, const Point *at) {
    *position_of(thing) = *at;
    ((void(__thiscall *)(void *))GAME_AT(0x446F90))(thing); /* CEntity::UpdateRwMatrix */
    ((void(__thiscall *)(void *))GAME_AT(0x532B00))(thing); /* CEntity::UpdateRwFrame */
}

float heading_of(uint8_t *thing) {
    const float *matrix = *(const float **)(thing + 0x14);
    return (matrix ? atan2f(matrix[1], matrix[0]) : *(float *)(thing + 0x10)) * 57.29578f;
}

uint8_t *thing_of(Pool *pool, uint32_t size, int handle) {
    int index = handle >> 8;
    return pool && handle > 0 && index < pool->size && pool->flags[index] == (uint8_t)handle ? pool->things + (uint32_t)index * size : NULL;
}

void light_person(uint8_t *body) {
    typedef uint8_t(__cdecl * FloorBelow)(const Point *, float lowest, uint8_t *hit, void **thing, int buildings, int vehicles, int people, int objects, int dummies, int through_glass, void *stored);
    uint8_t hit[0x2C] = {0};
    void *thing = NULL;
    Point from = *position_of(body);
    float night = *(const float *)GAME_AT(0x8D12C0), lowest = from.z - 2;
    from.z += 0.25f;
    if (((FloorBelow)GAME_AT(0x5674E0))(&from, lowest, hit, &thing, 1, 0, 0, 0, 0, 0, NULL))
        *(float *)(void *)(body + BRIGHTNESS_AT) = ((float)(hit[FLOOR_LIGHT_AT] & 15) * (1 - night) + (float)(hit[FLOOR_LIGHT_AT] >> 4) * night) / 30;
}

static int is_clear(const Point *from, const Point *to, int through_glass) {
    typedef uint8_t(__cdecl * IsClear)(const Point *, const Point *, int buildings, int vehicles, int people, int objects, int dummies, int through_glass, int camera);
    return ((IsClear)GAME_AT(0x56A490))(from, to, 1, 0, 0, 1, 0, through_glass, 0);
}
int clear_view(const Point *from, const Point *to) { return is_clear(from, to, 1); }
int clear_way(const Point *from, const Point *to) { return is_clear(from, to, 0); }

#define PAD GAME_AT(0xB73458)
#define LEFT_SHOULDER 4 /* in the state of the pad, which is a list of 16-bit numbers */
/* The game's own functions for "yes" and "no", so that the buttons are those of the control set that the player chose in GInput. They
 * return 0 while the player has no control. Together with the left shoulder, those buttons belong to other mods. */
static int just_down(uintptr_t function) {
    typedef uint8_t(__thiscall * JustDown)(void *pad);
    return !((const int16_t *)PAD)[LEFT_SHOULDER] && ((JustDown)GAME_AT(function))(PAD);
}
int pressed_yes(void) { return just_down(0x5411D0); }
int pressed_no(void) { return just_down(0x541200); }
void show_help(const char *text) { ((void(__cdecl *)(const char *, int, int, int))GAME_AT(0x588BE0))(text, 1, 0, 0); }

/* The parts of the graphics library and of the model list that we need for a screen. */
typedef struct { void *texture; uint8_t colour[4]; } Material;
typedef struct { uint8_t rest[0x20]; Material **materials; int material_count; } Geometry;
typedef struct { uint8_t rest[0x18]; Geometry *geometry; } Atomic;
typedef struct { uint8_t rest[0x0A]; int16_t archive; uint8_t more[0x10]; Atomic *atomic; } ModelInfo;
_Static_assert(offsetof(ModelInfo, atomic) == 0x1C && offsetof(Geometry, materials) == 0x20, "a model in the game");
typedef struct { void *dictionary; int16_t uses, parent; uint32_t name; } Archive;
#define TEXTURE_NAME 0x10 /* in a texture */

int set_screen(int model, const char *texture, uint8_t brightness) {
    const ModelInfo *info = ((ModelInfo **)GAME_AT(0xA9B0C8))[model];
    const Pool *archives = *(Pool **)GAME_AT(0xC8800C);
    if (!info || !info->atomic || !archives || info->archive < 0 || info->archive >= archives->size || archives->flags[info->archive] & 0x80) return 0;
    const Geometry *geometry = info->atomic->geometry;
    void *dictionary = ((const Archive *)(const void *)archives->things)[info->archive].dictionary;
    if (!geometry || geometry->material_count < 1 || !dictionary) return 0;
    Material *material = geometry->materials[0];
    if (!material->texture || _stricmp((const char *)material->texture + TEXTURE_NAME, texture)) {
        void *next = ((void *(__cdecl *)(void *, const char *))GAME_AT(0x7F39F0))(dictionary, texture); /* RwTexDictionaryFindNamedTexture */
        if (!next) return 0;
        ((void *(__cdecl *)(Material *, void *))GAME_AT(0x74DBC0))(material, next); /* RpMaterialSetTexture */
    }
    material->colour[0] = material->colour[1] = material->colour[2] = brightness;
    return 1;
}

static Pool *buildings(void) { return *(Pool **)GAME_AT(0xB74498); }
#define BUILDING_SIZE 0x38u

int is_building(const uint8_t *thing, int model, const Point *at) {
    const Pool *pool = buildings();
    uint32_t i = (uint32_t)(thing - pool->things) / BUILDING_SIZE;
    return !(pool->flags[i] & 0x80) && *(const int16_t *)(thing + MODEL_AT) == model && distance(position_of((uint8_t *)(uintptr_t)thing), at) < 0.1f;
}

uint8_t *find_building(int model, const Point *at) {
    const Pool *pool = buildings();
    for (int i = 0; pool && i < pool->size; i++)
        if (is_building(pool->things + (uint32_t)i * BUILDING_SIZE, model, at)) return pool->things + (uint32_t)i * BUILDING_SIZE;
    return NULL;
}

/* The game draws a building where the frame of its graphics object is, and writes that frame only once, when the building is loaded. */
void turn_thing(uint8_t *thing, int axis, float degrees) {
    uint8_t *object = *(uint8_t **)(thing + 0x18), *frame = object ? *(uint8_t **)(object + 4) : NULL;
    const float *matrix = *(const float **)(thing + 0x14);
    float turn[3][3] = {{0}}, heading = heading_of(thing) * 0.0174532925f, a = degrees * 0.0174532925f;
    const float upright[3][3] = {{cosf(heading), sinf(heading), 0}, {-sinf(heading), cosf(heading), 0}, {0, 0, 1}};
    if (!frame) return;
    float *now = (float *)(void *)(frame + 0x10);
    int b = (axis + 1) % 3, c = (axis + 2) % 3;
    turn[axis][axis] = 1;
    turn[b][b] = turn[c][c] = cosf(a);
    turn[b][c] = sinf(a);
    turn[c][b] = -sinf(a);
    for (int row = 0; row < 3; row++)
        for (int k = 0; k < 3; k++) {
            now[4 * row + k] = 0;
            for (int i = 0; i < 3; i++) now[4 * row + k] += turn[row][i] * (matrix ? matrix[4 * i + k] : upright[i][k]);
        }
    ((void(__cdecl *)(void *))GAME_AT(0x7F0910))(frame); /* RwFrameUpdateObjects */
}

float distance(const Point *a, const Point *b) {
    float x = a->x - b->x, y = a->y - b->y, z = a->z - b->z;
    return sqrtf(x * x + y * y + z * z);
}

#define MADE_BY_AT 0x484         /* 1: the game, 2: a script */
#define MISSION_PEOPLE 0xC0EC24  /* CPopulation::ms_nTotalMissionPeds */
#define INTELLIGENCE_AT 0x47C
#define PRIMARY_TASKS 4          /* physical response, event responses (2), and the task of a script (TASK_PRIMARY_PRIMARY) */

void make_script_char(uint8_t *body) {
    if (body[MADE_BY_AT] != 1) return;
    ((void(__thiscall *)(void *, uint8_t))GAME_AT(0x5E47E0))(body, 2); /* CPed::SetCharCreatedBy */
    ++*(int32_t *)GAME_AT(MISSION_PEOPLE);
}

int has_own_task(const uint8_t *body) {
    const uint8_t *intelligence = *(uint8_t *const *)(const void *)(body + INTELLIGENCE_AT);
    if (!intelligence) return 1;
    void *const *tasks = (void *const *)(const void *)(intelligence + 4); /* CTaskManager::m_aPrimaryTasks */
    for (int i = 0; i < PRIMARY_TASKS; i++)
        if (tasks[i]) return 1;
    return 0;
}

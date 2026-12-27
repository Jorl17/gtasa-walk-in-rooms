/* What the add-on uses of GTA San Andreas 1.0 US: a few variables, and the commands of the game's own scripts. */

#ifndef GAME_H
#define GAME_H

#include <windows.h>
#include <stdint.h>

typedef struct { float x, y, z; } Point;

typedef struct { uint8_t *things; const uint8_t *flags; int32_t size; } Pool;

/* Script commands by their number in the game. */
enum Command {
    GET_TIME_OF_DAY = 0x00BF,
    IS_POINT_ON_SCREEN = 0x00C2,
    CREATE_CHAR = 0x009A,
    CREATE_RANDOM_CHAR = 0x0376, /* one of the people who walk in this part of the map */
    DELETE_CHAR = 0x009B,
    CREATE_OBJECT = 0x029B, /* the one that puts the middle of the model at the point */
    DELETE_OBJECT = 0x0108,
    IS_CHAR_DEAD = 0x0118,
    SET_CHAR_HEADING = 0x0173,
    RELEASE_CHAR = 0x01C2,
    GET_CHAR_HEALTH = 0x0226,
    REQUEST_MODEL = 0x0247,
    HAS_MODEL_LOADED = 0x0248,
    RELEASE_MODEL = 0x0249,
    IS_CHAR_SHOOTING = 0x02E0,
    SET_OBJECT_COLLISION = 0x0382,
    DOES_OBJECT_EXIST = 0x03CA,
    FREEZE_CHAR_POSITION = 0x04D7,
    REQUEST_ANIMATION = 0x04ED,
    HAS_ANIMATION_LOADED = 0x04EE,
    REMOVE_ANIMATION = 0x04EF,
    TASK_GO_STRAIGHT_TO_COORD = 0x05D3,
    TASK_ACHIEVE_HEADING = 0x05D4,
    TASK_SMART_FLEE_CHAR = 0x05DD,
    TASK_WANDER_STANDARD = 0x05DE,
    TASK_HANDS_UP = 0x05C4,
    TASK_PLAY_ANIM_ALWAYS = 0x0812, /* nothing that happens around the person interrupts it */
    IS_PLAYER_TARGETTING_CHAR = 0x0457,
    TASK_PLAY_ANIM = 0x0605,
    GET_SCRIPT_TASK_STATUS = 0x062E,
    CLEAR_CHAR_TASKS = 0x0687,
    DRAW_LIGHT_WITH_RANGE = 0x09E5, /* for one frame. It lights people and objects, and not the buildings. */
};
#define TASK_FINISHED 7 /* GET_SCRIPT_TASK_STATUS: the person has no such task */
#define WALK 4
#define NEVER_WARP -2 /* the time of TASK_GO_STRAIGHT_TO_COORD. With any other one, the game moves the person when it has passed. */

/* Run one script command and return its condition. `types` has one letter for each argument: i for an int, f for a double, s for a
 * text, and p, without an argument, for the character of the player. The results are then in `results`. */
int command(enum Command number, const char *types, ...);
#define MOST_RESULTS 4
extern int32_t results[MOST_RESULTS];

uint32_t game_time(void); /* in milliseconds, stands still in the menu */
int game_minute(void);    /* 0 to 1439 */
#define SUNDAY 1
#define SATURDAY 7
int day_of_week(void);
typedef struct { int from[3], to[3], count; } Times; /* in minutes of the day */
int read_times(const char *text, Times *times); /* "7, 12, 13, 17": from 7 to 12 and from 13 to 17. Returns 0 when we cannot read it. */
int in_times(const Times *times);
#define MAY_RUN_VARIABLE 4 /* the local variable of a script that kit/people.py reserves for us */
void set_script_variable(const char *script, int variable, int value); /* does nothing while the script does not run */
int mission_runs(const char *script); /* the mission whose script has this name */
void light_person(uint8_t *body); /* make him as bright as the floor. The game does this only for people who walk. */
int in_cutscene(void);
int on_mission(void);
int player_drives(void);
const Point *player_position(void);   /* NULL while there is no player */
float player_heading(void);           /* in degrees, 0 is north, counter-clockwise */
const Point *camera_position(void);
float side_of_camera(const Point *at); /* -1: left of what the player sees, 1: right */
int clear_view(const Point *from, const Point *to); /* no building, door or object is between them. Glass does not count. */
int clear_way(const Point *from, const Point *to);  /* the same, and glass counts */
int radio_volume(void);               /* the setting of the player, 0 to 64 */
int pressed_yes(void);                /* the button for "yes" in a conversation */
int pressed_no(void);                 /* the button for "no" */
void show_help(const char *text);
uint8_t *thing_of(Pool *pool, uint32_t size, int handle); /* NULL when the handle is no longer in use */
Pool *people(void);
Pool *objects(void);
/* Give a model with one material another texture of its own archive, and set how bright it is, 0 to 255. Returns 0 while the model is not
 * loaded. */
int set_screen(int model, const char *texture, uint8_t brightness);
/* Turn a building or a thing of the map around one of its own axes (0, 1 or 2), from how it stands on the map. The collision does not turn.
 * thing: from find_building. */
void turn_thing(uint8_t *thing, int axis, float degrees);
uint8_t *find_building(int model, const Point *at); /* NULL while it is not loaded */
int is_building(const uint8_t *thing, int model, const Point *at);
#define PERSON_SIZE 0x7C4u
#define OBJECT_SIZE 0x19Cu

/* Fields of everything that has a place in the world. */
#define FLAGS_AT 0x1C
#define IS_VISIBLE 0x80u
#define MODEL_AT 0x22
#define OBJECT_KIND_AT 0x13C
#define KIND_NOT_SAVED 6 /* objects of kind 2 go into the save file */
Point *position_of(uint8_t *thing);
void put_exactly(uint8_t *thing, const Point *at); /* also what the game draws in this frame */
float heading_of(uint8_t *thing);
/* The handle of the person or object that the last command has created, or 0 when there is none. The first place in a list of the game gives
 * the handle 0 after every 127 uses. For us, 0 means nobody, so we delete that one (never CJ), and the next try gets another handle. */
static inline int created_handle(Pool *pool, enum Command delete_it) {
    int handle = results[0];
    if (handle == 0 && pool && pool->flags[0] == 0 && position_of(pool->things) != player_position()) command(delete_it, "i", 0);
    return handle > 0 ? handle : 0;
}

void log_line(const char *format, ...);
float distance(const Point *a, const Point *b);

/* A person whom the game made becomes one of a script, as the game does it for CREATE_RANDOM_CHAR_AS_DRIVER: CPed::SetCharCreatedBy and
 * the count of the people of scripts. RELEASE_CHAR undoes both. */
void make_script_char(uint8_t *body);
/* Whether a task of the game or of a script controls him now, and not only his own walk through the streets. */
int has_own_task(const uint8_t *body);

#endif

/* The people who belong to a home or to another place without a seller. Each one has a plan for the day: from which hour he uses which
 * spots, or is out. We create them near CJ only, at a place that the camera cannot see, and remove them in the same way.
 *
 * While a mission runs that has a point near the home, nobody goes outdoors or comes from there, and who is outdoors goes in or is removed
 * as soon as the camera does not see him.
 *
 * People walk along the lines between the points of the place, which kit/life.py checks against the plan of the room. */

#include "life.h"
#include "choice.h"
#include "errand.h"
#include "owner.h"
#include "person.h"
#include "settings.h"
#include "room.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MOST_PEOPLE 4
#define MOST_POINTS 40
#define MOST_LINKS 80
#define MOST_SPOTS 16
#define MOST_AWAY 4
#define MOST_HOURS 10
#define MOST_LOOPS 4
#define MOST_MISSIONS 12
#define EVERY_MS 200        /* how often we look at the people */
#define SEATED_MS 30000     /* the least time at a spot, and up to 2 times more */
#define STANDING_MS 8000
#define CJ_IS_CLOSE 20      /* metres. Until then, people are at home already. */
#define FORGET_FURTHER 15   /* metres beyond the radius of the home */
#define ALWAYS_FORGET 60
#define BLEND 4.0
#define AT_ONCE 1000.0      /* a change of the animation without a blend */
#define SEAT_HEIGHT -0.54f  /* of the hips in SEAT_idle, measured from the middle of the person */

/* What people do at a spot. The spot is where the body is. Many animations move the body away from the place that the game keeps for the
 * person, so we need that distance for each part: right and ahead of the person, in metres, from the animation files. */
typedef struct { const char *file, *name; int ms; float right, ahead, hips; } Motion;
typedef struct {
    const char *name;
    Motion in, out;   /* name NULL: none */
    float turned;     /* the person walks in with this difference to the direction of the spot, in degrees */
    Motion loops[MOST_LOOPS];
} Action;

#define SEATED {"PED", "SEAT_down", 1500, 0, -0.51f, SEAT_HEIGHT}, {"PED", "SEAT_up", 1200, 0, -0.51f, SEAT_HEIGHT}, 0
#define SEAT_LOOP {"PED", "SEAT_idle", 0, 0, -0.51f, SEAT_HEIGHT}
#define OFFICE(motion) {"INT_OFFICE", motion, 0, 0, 0, -0.40f}
#define STANDING {0}, {0}, 0
static const Action ACTIONS[] = {
    {"sit", SEATED, {SEAT_LOOP}},
    /* The hands are on a table or a desk in these. */
    {"at_table", SEATED, {OFFICE("OFF_Sit_Read"), OFFICE("OFF_Sit_Drink"), OFFICE("OFF_Sit_Idle_Loop")}},
    {"eat", SEATED, {{"FOOD", "FF_Sit_Eat1", 0, 0, -0.05f, -0.72f}, {"FOOD", "FF_Sit_Eat2", 0, 0, -0.05f, -0.72f}, {"FOOD", "FF_Sit_Look", 0, 0, -0.05f, -0.72f}}},
    {"lounge", {"INT_HOUSE", "LOU_In", 1800, 0, 0.84f, 0}, {"INT_HOUSE", "LOU_Out", 2000, 0, -0.84f, 0}, 180, {{"INT_HOUSE", "LOU_Loop", 0, 0, 0, 0}}},
    /* The person lies with the head to his right or left when one looks from the bed to where he gets up. */
    {"sleep_right", {"INT_HOUSE", "BED_In_L", 3300, -0.34f, 1, 0}, {"INT_HOUSE", "BED_Out_L", 3300, 0.34f, -1, 0}, 180, {{"INT_HOUSE", "BED_Loop_L", 0, 0, 0, 0}}},
    {"sleep_left", {"INT_HOUSE", "BED_In_R", 3300, 0.34f, 1, 0}, {"INT_HOUSE", "BED_Out_R", 3300, -0.34f, -1, 0}, 180, {{"INT_HOUSE", "BED_Loop_R", 0, 0, 0, 0}}},
    {"stand", STANDING, {{"DEALER", "DEALER_IDLE", 0, 0, 0, 0}, {"PED", "IDLE_stance", 0, 0, 0, 0}}},
    {"talk", STANDING, {{"PED", "IDLE_chat", 0, 0, 0, 0}, {"DEALER", "DEALER_IDLE", 0, 0, 0, 0}}},
    {"wash", STANDING, {{"INT_HOUSE", "wash_up", 0, 0, 0, 0}}},
    {"look", STANDING, {{"COP_AMBIENT", "Coplook_loop", 0, 0, 0, 0}, {"COP_AMBIENT", "Coplook_think", 0, 0, 0, 0}}},
};
#define ACTION_COUNT (int)(sizeof ACTIONS / sizeof *ACTIONS)

typedef struct { int point; Point at; float direction, up; const Action *action; } Spot; /* up: how much higher the body is there than on an ordinary seat */
typedef struct { int minute, spots[MOST_SPOTS], count; } Hours; /* count 0: out */
#define OUTSIDE -1
#define NOWHERE -2

typedef enum { ABSENT, WALKING, TURNING, GOING_IN, STAYING, GETTING_UP, BUSY } State; /* BUSY: he has left his spot for a short errand and comes back */
typedef struct {
    int model, type;
    Hours day[MOST_HOURS];
    int day_count;
    State state;
    int handle, health;
    int spot;                /* where he is or goes, or OUTSIDE, or NOWHERE */
    int from;                /* the spot where he gets up */
    int point;               /* the last point of the place that he passed */
    Point way[MOST_POINTS + 2];
    int way_points[MOST_POINTS + 2], way_count, step;
    const Motion *loop;
    Errand errand;
    Point seat;              /* where hold() has put him */
    float best;              /* the shortest distance to the next point until now */
    uint32_t since, until;   /* the start of this state or step, and when he does something else */
    int gone;                /* he ran away or died: he comes back on the next visit of CJ */
    Mind mind;               /* what he wants to do next */
} Person;
typedef struct {
    char name[40];
    Point centre;
    float radius;
    Point points[MOST_POINTS];
    int point_count, links[MOST_LINKS][2], link_count, street;
    Spot spots[MOST_SPOTS];
    int spot_count;
    Point away[MOST_AWAY];
    int away_count;
    Person people[MOST_PEOPLE];
    int person_count, active, has_animations; /* has_animations: we asked for the files */
    uint8_t outdoors[MOST_POINTS];
    char missions[MOST_MISSIONS][9];
    int mission_count;
    int empty_in_mission;    /* nobody is in the room either */
    int in_mission;          /* one of the missions runs now */
    uint32_t active_since;
} Home;
static Home *g_homes;
static int g_home_count;

int home_count(void) { return g_home_count; }

int is_from_home(const uint8_t *body) {
    for (int i = 0; i < g_home_count; i++)
        for (int k = 0; g_homes[i].active && k < g_homes[i].person_count; k++)
            if (g_homes[i].people[k].handle && body_of(g_homes[i].people[k].handle) == body) return 1;
    return 0;
}

int life_expects(void) {
    int n = 0;
    for (int i = 0; i < g_home_count; i++)
        for (int k = 0; g_homes[i].active && k < g_homes[i].person_count; k++) n += g_homes[i].people[k].state == ABSENT && !g_homes[i].people[k].gone;
    return n;
}

/* ------------------------------------------------------------------------------------------------------------- places and directions */

/* The point that is `right` and `ahead` metres from `at` for someone who looks in this direction. */
static Point beside(Point at, float degrees, float right, float ahead) {
    float a = degrees * 0.0174532925f;
    return (Point){at.x + right * cosf(a) - ahead * sinf(a), at.y + right * sinf(a) + ahead * cosf(a), at.z};
}

/* Where the game keeps a person whose body is at the spot during this motion. */
static Point place_for(const Spot *spot, float direction, const Motion *m) { return beside(spot->at, direction, -m->right, -m->ahead); }

/* Where people stand before they sit down, and after they got up. */
static Point stand_point(const Spot *spot) {
    return spot->action->in.name ? place_for(spot, spot->direction + spot->action->turned, &spot->action->in) : spot->at;
}

/* Find the shortest way along the lines. Writes the numbers of the points, with both ends, and returns how many, or 0 without a way. */
static int find_way(const Home *h, int from, int to, int *way) {
    float length[MOST_POINTS];
    int before[MOST_POINTS], done[MOST_POINTS] = {0}, count = 0;
    for (int i = 0; i < h->point_count; i++) { length[i] = 1e9f; before[i] = -1; }
    length[from] = 0;
    for (;;) {
        int next = -1;
        for (int i = 0; i < h->point_count; i++)
            if (!done[i] && length[i] < 1e9f && (next < 0 || length[i] < length[next])) next = i;
        if (next < 0) return 0;
        if (next == to) break;
        done[next] = 1;
        for (int i = 0; i < h->link_count; i++) {
            int a = h->links[i][0], b = h->links[i][1], other = a == next ? b : b == next ? a : -1;
            if (other < 0 || (h->in_mission && h->outdoors[other] && !h->outdoors[from])) continue;
            float d = length[next] + distance(&h->points[next], &h->points[other]);
            if (d < length[other]) { length[other] = d; before[other] = next; }
        }
    }
    for (int i = to; i >= 0; i = before[i]) count++;
    for (int i = to, k = count; i >= 0; i = before[i]) way[--k] = i;
    return count;
}

/* -------------------------------------------------------------------------------------------------------------------- the plan of a day */

static const Hours *hours_now(const Person *p) {
    int now = game_minute();
    const Hours *h = &p->day[p->day_count - 1]; /* before the first hour, the last one of yesterday counts */
    for (int i = 0; i < p->day_count; i++)
        if (p->day[i].minute <= now) h = &p->day[i];
    return h;
}

static int allowed(const Person *p, int spot) {
    const Hours *h = hours_now(p);
    if (!h->count) return spot == OUTSIDE;
    for (int i = 0; i < h->count; i++)
        if (h->spots[i] == spot) return 1;
    return 0;
}

static int taken(const Home *h, const Person *me, int spot) {
    for (int i = 0; i < h->person_count; i++)
        if (&h->people[i] != me && h->people[i].state != ABSENT && h->people[i].spot == spot) return 1;
    return 0;
}

/* Whether a mission leaves this spot, or OUTSIDE, to our people. */
static int is_open(const Home *h, int spot) {
    return !h->in_mission || (spot >= 0 && !h->empty_in_mission && !h->outdoors[h->spots[spot].point]);
}

/* What each action gives somebody who needs something. */
static void gives_of(const Action *a, float *gives) {
    static const struct { const char *name; float gives[NEED_COUNT]; } GIVES[] = {
        /*              hunger thirst rest curious company business */
        {"sit", {0, 0, 1, .1f, 0, 0}},     {"at_table", {0, .2f, .5f, 0, 0, .5f}}, {"eat", {1, .3f, .3f, 0, .1f, 0}},
        {"lounge", {0, 0, .8f, .3f, 0, 0}}, {"sleep_right", {0, 0, 1, 0, 0, 0}},  {"sleep_left", {0, 0, 1, 0, 0, 0}},
        {"stand", {0, 0, .1f, .2f, 0, .1f}}, {"talk", {0, 0, 0, .1f, 1, 0}},    {"wash", {0, 0, 0, 0, 0, .8f}}, {"look", {0, 0, 0, .7f, 0, .1f}},
    };
    memset(gives, 0, sizeof(float) * NEED_COUNT);
    for (int i = 0; i < (int)(sizeof GIVES / sizeof *GIVES); i++)
        if (!strcmp(GIVES[i].name, a->name)) memcpy(gives, GIVES[i].gives, sizeof GIVES[i].gives);
}

/* One of the free spots, from what he needs now and what he has not done lately. */
static int choose_spot(const Home *h, Person *p, const int *found, int count) {
    int ids[MOST_SPOTS];
    float gives[MOST_SPOTS][NEED_COUNT];
    for (int i = 0; i < count; i++) {
        ids[i] = (int)(h->spots[found[i]].action - ACTIONS);
        gives_of(h->spots[found[i]].action, gives[i]);
    }
    grow_needs(&p->mind, game_minute());
    int i = choose_action(&p->mind, ids, (const float (*)[NEED_COUNT])gives, count);
    if (i < 0) i = rand() % count;
    did_action(&p->mind, ids[i], gives[i]);
    return found[i];
}

/* Choose a free spot for this hour, another one than now when there is one. When a mission closes all of them, somebody who is here stays in
 * the room, at any spot. */
static int choose(const Home *h, Person *p) {
    const Hours *hours = hours_now(p);
    int found[MOST_SPOTS], count = 0;
    if (!hours->count && !h->in_mission) return OUTSIDE;
    for (int i = 0; i < hours->count; i++)
        if (hours->spots[i] != p->spot && is_open(h, hours->spots[i]) && !taken(h, p, hours->spots[i])) found[count++] = hours->spots[i];
    if (count) return choose_spot(h, p, found, count);
    if (p->spot >= 0 && is_open(h, p->spot) && (h->in_mission || allowed(p, p->spot))) return p->spot;
    if (!h->in_mission || p->state == ABSENT) return NOWHERE;
    for (int i = 0; i < h->spot_count; i++)
        if (is_open(h, i) && !taken(h, p, i)) found[count++] = i;
    return count ? choose_spot(h, p, found, count) : NOWHERE;
}

/* ---------------------------------------------------------------------------------------------------------------------- what people do */

static uint8_t *body(const Person *p) { return body_of(p->handle); }

static void enter(Person *p, State state) {
    p->state = state;
    p->since = game_time();
}

static void play(const Person *p, const Motion *m, int loop, double blend) {
    command(TASK_PLAY_ANIM, "issfiiiii", p->handle, m->name, m->file, blend, loop, 0, 0, !loop, loop ? -1 : m->ms);
}

/* Put a person at the spot for one part of the action. The body stays where it is, and only the place of the person in the game changes. */
static void hold(Person *p, const Spot *spot, float direction, const Motion *m) {
    Point at = place_for(spot, direction, m);
    if (m->hips) at.z += SEAT_HEIGHT - m->hips;
    at.z += spot->up;
    command(FREEZE_CHAR_POSITION, "ii", p->handle, 1);
    *position_of(body(p)) = at;
    p->seat = at;
    command(SET_CHAR_HEADING, "if", p->handle, (double)direction);
}

/* The animations end at the height of an ordinary seat. While somebody sits down or gets up, we raise or lower him by the difference, a
 * little each time. part: 0 when he stands, 1 when he sits. */
static void lift(const Person *p, const Spot *spot, float part) {
    position_of(body(p))->z = spot->at.z + spot->up * fminf(fmaxf(part, 0), 1);
}

/* Two people in a home never have the same motion at the same time. */
static const Motion *choose_loop(const Home *h, const Person *me, const Action *action) {
    int count = 0;
    while (count < MOST_LOOPS && action->loops[count].name) count++;
    for (int first = rand() % count, i = 0; i < count; i++) {
        const Motion *m = &action->loops[(first + i) % count];
        int used = 0;
        for (int k = 0; k < h->person_count; k++) used |= &h->people[k] != me && h->people[k].state == STAYING && !strcmp(h->people[k].loop->name, m->name);
        if (!used) return m;
    }
    return &action->loops[0];
}

static void stay(const Home *h, Person *p, double blend) {
    const Spot *spot = &h->spots[p->spot];
    p->loop = choose_loop(h, p, spot->action);
    hold(p, spot, spot->direction, p->loop);
    play(p, p->loop, 1, blend);
    enter(p, STAYING);
    int least = spot->action->in.name ? SEATED_MS : STANDING_MS;
    p->until = game_time() + (uint32_t)(least + rand() % (2 * least));
}

static void next_step(Person *p) {
    const Point *to = &p->way[p->step];
    command(TASK_GO_STRAIGHT_TO_COORD, "ifffii", p->handle, (double)to->x, (double)to->y, (double)to->z, WALK, NEVER_WARP);
    p->best = 1e9f;
    p->since = game_time();
}

/* Start to walk to a spot, or out of the house. */
static void walk_to(const Home *h, Person *p, int spot) {
    int numbers[MOST_POINTS], count = find_way(h, p->point, spot == OUTSIDE ? h->street : h->spots[spot].point, numbers);
    if (!count) return;
    for (int i = 0; i < count; i++) {
        p->way[i] = h->points[numbers[i]];
        p->way_points[i] = numbers[i];
    }
    p->way[count] = spot == OUTSIDE ? h->away[rand() % h->away_count] : stand_point(&h->spots[spot]);
    p->way_points[count] = numbers[count - 1];
    p->way_count = count + 1;
    p->step = 0;
    p->spot = spot;
    command(FREEZE_CHAR_POSITION, "ii", p->handle, 0);
    enter(p, WALKING);
    next_step(p);
}

static void release(Person *p) {
    free_person(p->handle);
    let_go(p->handle);
    p->handle = 0;
    p->spot = NOWHERE;
    enter(p, ABSENT);
}

static void leave_spot(const Home *h, Person *p, int goal) {
    const Spot *spot = &h->spots[p->spot];
    p->point = spot->point;
    if (spot->action->out.name) {
        hold(p, spot, spot->direction, &spot->action->out);
        play(p, &spot->action->out, 0, AT_ONCE);
        enter(p, GETTING_UP);
        p->until = p->since + (uint32_t)spot->action->out.ms;
        p->from = p->spot;
        p->spot = goal; /* he keeps the place for himself while he gets up */
    } else walk_to(h, p, goal);
}

static void create(Home *h, Person *p) {
    int spot = choose(h, p);
    if (spot == NOWHERE || spot == OUTSIDE || people_of_places(is_from_home) >= most_people() || !free_places()) return;
    /* He is at home already when CJ comes near. Later he comes from the street. */
    int at_home = game_time() - h->active_since < 4000 || distance(player_position(), &h->centre) > CJ_IS_CLOSE;
    if (!at_home && h->in_mission) return;
    Point at = at_home ? h->spots[spot].at : h->away[rand() % h->away_count];
    if (visible(&at)) return;
    p->handle = create_person(p->model, p->type, &at);
    if (!p->handle) return;
    take_person(p->handle, HOME_OWNS);
    p->health = health_of(p->handle);
    p->spot = spot;
    log_line("%s: person %d, model %d, %s.", h->name, p->handle, p->model, at_home ? "is at home" : "comes home");
    if (at_home) {
        p->point = h->spots[spot].point;
        stay(h, p, AT_ONCE);
    } else {
        p->point = h->street;
        walk_to(h, p, spot);
    }
}

static void walk(const Home *h, Person *p) {
    const Point *here = position_of(body(p)), *to = &p->way[p->step];
    float left = hypotf(to->x - here->x, to->y - here->y);
    int last = p->step == p->way_count - 1;
    if (left < p->best - 0.1f) {
        p->best = left;
        p->since = game_time();
    }
    if (left < (last ? 0.25f : 0.5f)) {
        p->point = p->way_points[p->step];
        if (!last) {
            p->step++;
            next_step(p);
        } else if (p->spot == OUTSIDE) {
            log_line("%s: person %d is out.", h->name, p->handle);
            command(TASK_WANDER_STANDARD, "i", p->handle);
            release(p);
        } else {
            command(TASK_ACHIEVE_HEADING, "if", p->handle, (double)(h->spots[p->spot].direction + h->spots[p->spot].action->turned));
            enter(p, TURNING);
        }
        return;
    }
    if (game_time() - p->since > 12000 && !visible(here) && !visible(to)) {
        log_line("%s: person %d is stuck near %.1f %.1f, so we put him at his next point.", h->name, p->handle, here->x, here->y);
        *position_of(body(p)) = *to;
        next_step(p);
    } else {
        command(GET_SCRIPT_TASK_STATUS, "ii", p->handle, TASK_GO_STRAIGHT_TO_COORD);
        if (results[0] == TASK_FINISHED) next_step(p); /* something interrupted him */
    }
}

/* Remove somebody who is in the way of the mission. Returns 0 while the player sees him. */
static int remove_unseen(const Home *h, Person *p) {
    if (visible(position_of(body(p)))) return 0;
    log_line("%s: person %d is gone because of a mission.", h->name, p->handle);
    free_person(p->handle);
    command(DELETE_CHAR, "i", p->handle);
    p->handle = 0;
    p->spot = NOWHERE;
    enter(p, ABSENT);
    return 1;
}

/* Somebody in the room who is on his way out gets another goal. */
static void turn_back(const Home *h, Person *p) {
    int goal = choose(h, p);
    if (goal < 0) return;
    if (p->state == WALKING) walk_to(h, p, goal);
    else p->spot = goal;
}

static void update_person(Home *h, Person *p, int shooting) {
    if (p->state == ABSENT) {
        if (!p->gone) create(h, p);
        return;
    }
    if (!body(p) || command(IS_CHAR_DEAD, "i", p->handle)) {
        if (body(p)) release(p);
        p->handle = 0;
        p->gone = 1;
        enter(p, ABSENT);
        return;
    }
    if (runs_away(p->handle, p->health, shooting)) {
        log_line("%s: person %d runs away.", h->name, p->handle);
        free_person(p->handle);
        p->handle = 0;
        p->spot = NOWHERE;
        p->gone = 1;
        enter(p, ABSENT);
        return;
    }
    if (h->in_mission) {
        int in_the_way = h->empty_in_mission || h->outdoors[p->point];
        if (in_the_way && remove_unseen(h, p)) return;
        if (!in_the_way && (p->state == WALKING || p->state == GETTING_UP) && !is_open(h, p->spot)) turn_back(h, p);
    }
    const Spot *spot = p->spot >= 0 ? &h->spots[p->spot] : NULL;
    uint32_t passed = game_time() - p->since;
    switch (p->state) {
    case WALKING: walk(h, p); break;
    case TURNING:
        if (passed < 900) break;
        if (spot->action->in.name) {
            hold(p, spot, spot->direction + spot->action->turned, &spot->action->in);
            lift(p, spot, 0);
            play(p, &spot->action->in, 0, BLEND);
            enter(p, GOING_IN);
        } else stay(h, p, BLEND);
        break;
    case GOING_IN:
        lift(p, spot, (float)passed / (float)spot->action->in.ms);
        if (passed >= (uint32_t)spot->action->in.ms - EVERY_MS / 2) stay(h, p, AT_ONCE);
        break;
    case STAYING:
        if (allowed(p, p->spot) && is_open(h, p->spot) && game_time() < p->until) break;
        int goal = choose(h, p), stands = !spot->action->in.name && allowed(p, p->spot) && !h->in_mission;
        if (stands && (goal == p->spot || goal == NOWHERE || rand() % 3) && start_errand(&p->errand, p->handle, spot->direction)) enter(p, BUSY);
        else if (stands && (goal == p->spot || goal == NOWHERE)) p->until = game_time() + 1000; /* he looks for something else to do soon */
        else if (goal == p->spot || goal == NOWHERE) {
            if (spot->action->loops[1].name) stay(h, p, BLEND);
            else p->until = game_time() + SEATED_MS;
        }
        else leave_spot(h, p, goal);
        break;
    case GETTING_UP:
        lift(p, &h->spots[p->from], 1 - (float)passed / (float)(p->until - p->since));
        if (game_time() >= p->until) walk_to(h, p, p->spot);
        break;
    case BUSY:
        if (!update_errand(&p->errand, p->handle)) stay(h, p, BLEND);
        break;
    case ABSENT: break;
    }
}

/* ------------------------------------------------------------------------------------------------------------------------------- homes */

static void each_animation(const Home *h, void (*use)(const char *file)) {
    use(ERRAND_ANIMATIONS);
    use(KNEELING_ANIMATIONS);
    for (int i = 0; i < h->spot_count; i++) {
        const Action *a = h->spots[i].action;
        if (a->in.name) use(a->in.file);
        for (int k = 0; k < MOST_LOOPS && a->loops[k].name; k++) use(a->loops[k].file);
    }
}

static int animations_loaded(const Home *h) {
    if (!has_animations(ERRAND_ANIMATIONS) || !has_animations(KNEELING_ANIMATIONS)) return 0;
    for (int i = 0; i < h->spot_count; i++) {
        const Action *a = h->spots[i].action;
        if (a->in.name && !has_animations(a->in.file)) return 0;
        for (int k = 0; k < MOST_LOOPS && a->loops[k].name; k++)
            if (!has_animations(a->loops[k].file)) return 0;
    }
    return 1;
}

/* Returns 1 when nobody is left. */
static int empty(Home *h, int at_once) {
    int left = 0;
    for (int i = 0; i < h->person_count; i++) {
        Person *p = &h->people[i];
        if (p->state != ABSENT && body(p)) {
            if (!at_once && visible(position_of(body(p)))) { left = 1; continue; }
            free_person(p->handle);
            command(DELETE_CHAR, "i", p->handle);
        }
        p->handle = p->gone = 0;
        p->spot = NOWHERE;
        enter(p, ABSENT);
    }
    return !left;
}

static void look_for_missions(Home *h) {
    int runs = 0;
    for (int i = 0; i < h->mission_count && !runs; i++) runs = mission_runs(h->missions[i]);
    if (runs != h->in_mission) log_line("%s: a mission %s.", h->name, runs ? "needs the place outdoors" : "has ended");
    h->in_mission = runs;
}

static void update_home(Home *h, int shooting) {
    float away = distance(player_position(), &h->centre);
    if (in_cutscene() || away > h->radius + FORGET_FURTHER) {
        if (h->active && !empty(h, in_cutscene() || away > h->radius + ALWAYS_FORGET)) return;
        if (h->active) log_line("%s: empty.", h->name);
        if (h->has_animations) each_animation(h, release_animations);
        h->active = h->has_animations = 0;
        return;
    }
    if (!h->active) {
        if (away > h->radius) return;
        if (!h->has_animations) each_animation(h, request_animations);
        h->has_animations = 1;
        if (!animations_loaded(h)) return;
        h->active = 1;
        h->active_since = game_time();
        log_line("%s: CJ is near.", h->name);
    }
    look_for_missions(h);
    for (int i = 0; i < h->person_count; i++) update_person(h, &h->people[i], shooting);
}

/* See keep_guests_on_seats() in crowd.c. */
void keep_homes_on_seats(void) {
    for (int i = 0; i < g_home_count; i++)
        for (int k = 0; g_homes[i].active && k < g_homes[i].person_count; k++) {
            const Person *p = &g_homes[i].people[k];
            if (p->state == STAYING && p->spot >= 0 && g_homes[i].spots[p->spot].action->in.name && body(p)) put_exactly(body(p), &p->seat);
        }
}

void update_life(void) {
    static uint32_t last;
    if (!player_position() || game_time() - last < EVERY_MS) return;
    last = game_time();
    int shooting = command(IS_CHAR_SHOOTING, "p");
    for (int i = 0; i < g_home_count; i++) update_home(&g_homes[i], shooting);
}

/* ------------------------------------------------------------------------------------------------------------------------- the settings */

static const Action *action_of(const char *name) {
    for (int i = 0; i < ACTION_COUNT; i++)
        if (!strcmp(ACTIONS[i].name, name)) return &ACTIONS[i];
    return NULL;
}

/* A day is written as "6:3|4, 8:out, 18:2": from 6 o'clock at spot 3 or 4, from 8 out, from 18 at spot 2. */
static int read_day(char *line, const Home *h, Person *p) {
    char *rest = NULL;
    for (char *part = strtok_s(line, ", ", &rest); part; part = strtok_s(NULL, ", ", &rest)) {
        Hours *hours = &p->day[p->day_count];
        char *spots = strchr(part, ':');
        if (!spots || p->day_count == MOST_HOURS) return 0;
        hours->minute = (int)(atof(part) * 60);
        if (p->day_count && hours->minute <= hours[-1].minute) return 0;
        p->day_count++;
        if (!strcmp(++spots, "out")) continue;
        for (char *s = spots; s; s = strchr(s, '|') ? strchr(s, '|') + 1 : NULL) {
            int spot = atoi(s) - 1;
            if (spot < 0 || spot >= h->spot_count || hours->count == MOST_SPOTS) return 0;
            hours->spots[hours->count++] = spot;
        }
    }
    return p->day_count > 0;
}

/* Returns the first setting that we cannot read, or NULL. */
static const char *read_home(const char *path, const char *section, Home *h) {
    char line[512], word[24], *rest = NULL;
    if (!read_numbered(path, section, "Name", 0, h->name, sizeof h->name)) return "Name";
    read_numbered(path, section, "Centre", 0, line, sizeof line);
    if (sscanf(line, "%f , %f , %f , %f", &h->centre.x, &h->centre.y, &h->centre.z, &h->radius) != 4) return "Centre";
    while (h->point_count < MOST_POINTS && read_numbered(path, section, "Point", h->point_count + 1, line, sizeof line)) {
        Point *at = &h->points[h->point_count++];
        if (sscanf(line, "%f , %f , %f", &at->x, &at->y, &at->z) != 3) return "Point";
    }
    read_numbered(path, section, "Links", 0, line, sizeof line);
    for (char *part = strtok_s(line, ", ", &rest); part; part = strtok_s(NULL, ", ", &rest)) {
        int a, b;
        if (h->link_count == MOST_LINKS || sscanf(part, "%d-%d", &a, &b) != 2 || a < 1 || b < 1 || a > h->point_count || b > h->point_count) return "Links";
        h->links[h->link_count][0] = a - 1;
        h->links[h->link_count++][1] = b - 1;
    }
    h->street = read_number(section, "Street", 0, path) - 1;
    if (h->street < 0 || h->street >= h->point_count) return "Street";
    read_numbered(path, section, "Outdoors", 0, line, sizeof line);
    for (char *part = strtok_s(line, ", ", &rest); part; part = strtok_s(NULL, ", ", &rest)) {
        int point = atoi(part);
        if (point < 1 || point > h->point_count) return "Outdoors";
        h->outdoors[point - 1] = 1;
    }
    read_numbered(path, section, "Missions", 0, line, sizeof line);
    for (char *part = strtok_s(line, ", ", &rest); part; part = strtok_s(NULL, ", ", &rest)) {
        if (h->mission_count == MOST_MISSIONS || strlen(part) > 7) return "Missions";
        strcpy(h->missions[h->mission_count++], part);
    }
    h->empty_in_mission = read_number(section, "EmptyInMission", 0, path);
    while (h->away_count < MOST_AWAY && read_numbered(path, section, "Away", h->away_count + 1, line, sizeof line)) {
        Point *at = &h->away[h->away_count++];
        if (sscanf(line, "%f , %f , %f", &at->x, &at->y, &at->z) != 3) return "Away";
    }
    if (!h->away_count) return "Away";
    while (h->spot_count < MOST_SPOTS && read_numbered(path, section, "Spot", h->spot_count + 1, line, sizeof line)) {
        Spot *s = &h->spots[h->spot_count++];
        if (sscanf(line, "%d , %f , %f , %f , %f , %f , %23s", &s->point, &s->at.x, &s->at.y, &s->at.z, &s->direction, &s->up, word) != 7) return "Spot";
        s->action = action_of(word);
        if (--s->point < 0 || s->point >= h->point_count || !s->action) return "Spot";
    }
    while (h->person_count < MOST_PEOPLE && read_numbered(path, section, "Person", h->person_count + 1, line, sizeof line)) {
        Person *p = &h->people[h->person_count++];
        new_mind(&p->mind);
        p->spot = NOWHERE;
        if (sscanf(line, "%d , %d", &p->model, &p->type) != 2) return "Person";
        read_numbered(path, section, "Day", h->person_count, line, sizeof line);
        if (!read_day(line, h, p)) return "Day";
    }
    return h->person_count ? NULL : "Person";
}

void read_life(const char *path) {
    char section[16];
    if (!read_number("General", "People", 1, path)) return;
    int last = last_section(path, "Home");
    g_home_count = 0;
    g_homes = new_list(last, sizeof *g_homes);
    for (int i = 1; i <= last; i++) {
        snprintf(section, sizeof section, "Home%d", i);
        if (!has_section(path, section)) continue;
        Home *h = &g_homes[g_home_count];
        memset(h, 0, sizeof *h);
        const char *wrong = read_home(path, section, h);
        if (wrong) log_line("We cannot read %s in [%s].", wrong, section);
        else g_home_count++;
    }
}

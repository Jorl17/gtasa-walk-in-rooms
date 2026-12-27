/* The people who stand or sit in the places: staff and guests. All places share one limit, and the places where CJ can see somebody come
 * first. A place can also have a script that makes its own people. That script asks us whether it may.
 *
 * Guests come in from the street through a door, use a few things and leave again (visitor.c). Open San Andreas takes passers-by as
 * customers for its shops. Where nobody walks past, we bring somebody.
 *
 * People appear and disappear only where the player cannot see them, or as far away as the game itself creates passers-by. */

#include "crowd.h"
#include "errand.h"
#include "life.h"
#include "owner.h"
#include "passer.h"
#include "person.h"
#include "place.h"
#include "room.h"
#include "settings.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define EVERY_MS 200
#define LOOK_AGAIN_MS 400 /* after the camera saw the place of somebody who should appear or disappear */
#define REACH 65.0f       /* metres from CJ to a door or window. Places farther away are empty. */
#define FAR_AWAY 50.0f    /* metres. Here people can appear in view. The game creates passers-by in view from about 42 m. */
#define BEHIND 15.0f      /* metres that a door or window counts as farther away while CJ cannot look into it */
#define A_FEW 4           /* how many people a place gets before the places after it get any */
#define KEEP 5.0f         /* metres that a place with people counts as nearer, so that two places do not take turns */
#define NEAR_SHOP 15.0f   /* metres along x and y from CJ to the middle of a shop that needs a passer-by */
#define SELLERS_SOON 85.0f /* metres. Open San Andreas shows its sellers from 70 m (cost.py), and we leave places for them before that. */
#define AT_COUNTER 20.0f
#define ON_CHAIR 0.35f
#define LOOK_FOR_PASSERS_MS 2000
#define NEXT_PASSER_MS 15000
#define MOST_IN_LONELY 2  /* visitors in a place with no other one near it */
#define JUMP 30.0f        /* metres. The camera does this in one step only when the game puts CJ somewhere else, behind a dark screen. */
#define ARRIVAL_MS 2500
#define HANDS_UP_MS 4000
#define FILL_MS 4000      /* after CJ comes into reach of a place, its guests are there already */
#define TESTS_IN_AN_UPDATE 1 /* lines of a way, each some 60 tests of a line of sight */
#define SHORTEST_PAUSE_MS 8000 /* between two guests who come in, in the busiest hour. Quiet hours make it longer. */
#define LONGER_PAUSE_MS 30000

/* How busy each kind of place is in each hour, 0 to 1. Two lines for each kind: a working day and the weekend. */
#define MOST_KINDS 8
#define NIGHTLIFE 1 /* the kind of a bar, from KINDS in kit/crowd.py */
static float g_busy[2 * MOST_KINDS][24];
static Place *g_places;
static int g_place_count;
static Place **g_near; /* the places that count now, from the nearest to the farthest */
static int g_near_count;

int crowd_place_count(void) { return g_place_count; }

Place *crowd_places(int *count) {
    *count = g_place_count;
    return g_places;
}

static int guests_here(const Place *p) {
    int n = 0;
    for (int i = 0; i < p->guest_count; i++) n += p->guests[i].handle != 0;
    return n;
}

static float distance_from(const Place *p, const Point *cj) {
    if (in_place_room(&p->room, cj, 1)) return 0;
    float best = 1e9f;
    for (int i = 0; i < p->room.opening_count; i++) {
        const Opening *o = &p->room.openings[i];
        float x = cj->x - o->x, y = cj->y - o->y;
        best = fminf(best, hypotf(x, y) + (x * o->out_x + y * o->out_y > 0 ? 0 : BEHIND));
    }
    return best;
}

/* Whether we still have to clear up a place that CJ has left. */
static int is_in_use(const Place *p) {
    if (p->has_animations || p->script.may_run) return 1;
    for (int i = 0; i < p->guest_count; i++)
        if (p->guests[i].handle || p->guests[i].gone) return 1;
    return 0;
}

/* Fill g_near. */
static void find_near(void) {
    const Point *cj = player_position();
    g_near_count = 0;
    for (int i = 0; i < g_place_count; i++) {
        Place *p = &g_places[i];
        float x = cj->x - p->room.middle.x, y = cj->y - p->room.middle.y;
        if (x * x + y * y > p->around * p->around && !is_in_use(p)) continue;
        int k = g_near_count++;
        p->away = distance_from(p, cj) - (guests_here(p) || p->script.may_run ? KEEP : 0);
        for (; k > 0 && g_near[k - 1]->away > p->away; k--) g_near[k] = g_near[k - 1];
        g_near[k] = p;
    }
}

static int is_ours(const uint8_t *body) {
    for (int i = 0; i < g_near_count; i++)
        for (int k = 0; k < g_near[i]->guest_count; k++)
            if (g_near[i]->guests[k].handle && body_of(g_near[i]->guests[k].handle) == body) return 1;
    return 0;
}

/* People of homes, and everybody else in one of the rooms: sellers, customers and people of missions. Those of a script that runs with our
 * permission have their part of the limit already. People whom other mods put in the street do not count. */
static int other_people(void) {
    const Pool *pool = people();
    int n = 0;
    for (int i = 0; i < g_near_count; i++) g_near[i]->script.expected = g_near[i]->script.may_run ? g_near[i]->script.size : 0;
    for (int i = 0; pool && i < pool->size; i++) {
        uint8_t *body = pool->things + (uint32_t)i * PERSON_SIZE;
        if (pool->flags[i] & 0x80 || !is_scripted(body) || is_ours(body)) continue;
        if (!is_from_home(body) && !in_any_place_room(position_of(body))) continue;
        int k = 0;
        while (k < g_near_count && !(g_near[k]->script.expected && in_place_room(&g_near[k]->room, position_of(body), 0))) k++;
        if (k < g_near_count) g_near[k]->script.expected--;
        else n++;
    }
    return n;
}

/* How many sellers of the shops around CJ do not exist yet. */
static int expected_sellers(void) {
    const Pool *pool = people();
    const Point *cj = player_position();
    int expected = 0;
    for (int i = 0; i < g_near_count; i++) {
        const Place *p = g_near[i];
        if (!p->sellers || hypotf(cj->x - p->counter.x, cj->y - p->counter.y) > SELLERS_SOON) continue;
        int missing = p->sellers;
        for (int k = 0; pool && k < pool->size && missing; k++) {
            uint8_t *body = pool->things + (uint32_t)k * PERSON_SIZE;
            if (pool->flags[k] & 0x80 || !is_scripted(body) || is_ours(body)) continue;
            missing -= hypotf(position_of(body)->x - p->counter.x, position_of(body)->y - p->counter.y) < AT_COUNTER;
        }
        expected += missing;
    }
    return expected;
}

/* Tell the script of a place whether it may have people. Returns how many people of the limit it takes. They are
 * still there when we have just told it to let them go. */
static int ask_script(OwnScript *s, int wanted, int may_show) {
    int had_people = s->may_run;
    if (wanted != s->may_run && game_time() >= s->next_look) {
        int seen = 0;
        for (int i = 0; i < s->spot_count && !seen && !may_show; i++) seen = visible(&s->spots[i]);
        if (seen) s->next_look = game_time() + LOOK_AGAIN_MS;
        else s->may_run = wanted;
    }
    if (s->size) set_script_variable(s->name, MAY_RUN_VARIABLE, s->may_run);
    return had_people || s->may_run ? s->size : 0;
}

/* Hold the people of a script exactly on their seats, until something happens to them. Only people who belong to nobody else. */
static void hold_on_chairs(OwnScript *s, int shooting) {
    const Pool *pool = people();
    for (int i = 0; i < s->chair_count; i++) {
        Chair *c = &s->chairs[i];
        uint8_t *body = body_of(c->handle);
        if (c->handle && (!body || !s->may_run || health_of(c->handle) < c->health || (shooting && distance(player_position(), &c->at) < AT_COUNTER))) {
            if (body) command(FREEZE_CHAR_POSITION, "ii", c->handle, 0);
            free_person(c->handle);
            c->handle = 0;
            continue;
        }
        if (c->handle || !s->may_run || shooting) continue;
        for (int k = 0; pool && k < pool->size; k++) {
            body = pool->things + (uint32_t)k * PERSON_SIZE;
            if (pool->flags[k] & 0x80 || !is_scripted(body)) continue;
            Point *at = position_of(body);
            if (hypotf(at->x - c->at.x, at->y - c->at.y) > ON_CHAIR || fabsf(at->z - c->at.z) > 1.5f) continue;
            int handle = k << 8 | pool->flags[k];
            if (!take_person(handle, SEAT_OWNS)) continue; /* one of ours, or held on another seat */
            c->handle = handle;
            c->health = health_of(c->handle);
            command(FREEZE_CHAR_POSITION, "ii", c->handle, 1);
            *at = c->at;
            break;
        }
    }
}

/* ----------------------------------------------------------------------------------------------------------------------- one person */

static int unseen(Guest *g, const Point *at, int may_show) {
    if (may_show || distance(camera_position(), at) > FAR_AWAY) return 1;
    if (game_time() < g->next_look) return 0;
    if (!visible(at)) return 1;
    g->next_look = game_time() + LOOK_AGAIN_MS;
    return 0;
}

/* At his own spot from the settings. Staff are always there like this, and guests of a place without a way to a free thing. */
static int appear(Place *p, Guest *g, int may_show) {
    const Point body = g->at;
    if ((g->file[0] && !has_animations(g->file)) || !unseen(g, &body, may_show)) return 0;
    g->handle = create_person(g->model, g->type, &body);
    if (!g->handle) return 0;
    take_person(g->handle, PLACE_OWNS);
    if (g->is_held) {
        command(FREEZE_CHAR_POSITION, "ii", g->handle, 1);
        *position_of(body_of(g->handle)) = g->at;
    }
    command(SET_CHAR_HEADING, "if", g->handle, (double)g->heading);
    if (g->motion[0]) command(TASK_PLAY_ANIM_ALWAYS, "issfiiiii", g->handle, g->motion, g->file, 1000.0, 1, 0, 0, 0, -1);
    light_person(body_of(g->handle));
    start_guest(p, g);
    g->seated = g->is_held;
    log_line("%s: model %d appears, %.0f m from the camera.", p->name, g->model, distance(camera_position(), &body));
    return 1;
}

/* A guest appears at a free thing of the room, with something to do there. */
static int appear_somewhere(Place *p, Guest *g, int may_show) {
    int use, stop = choose_first(p, g, 0, &use), k = (int)(g - p->guests);
    if (stop < 0) return p->ways->stops[k].taken ? 0 : appear(p, g, may_show); /* somebody else can be at his spot */
    const Stop *s = &p->ways->stops[stop];
    Point body = s->stand;
    if (s->seated) {
        const Clip *c = &USES[use].loops[0];
        float a = s->heading * 0.0174532925f;
        body = (Point){s->at.x + sinf(a) * c->ahead, s->at.y - cosf(a) * c->ahead, s->hips - c->hips};
    }
    if (!has_animations(USES[use].loops[0].file) || !unseen(g, &body, may_show)) return 0;
    int model = is_twin(p, g, g->model) ? new_model(p, g) : g->model;
    if (!model) return 0;
    g->model = model;
    g->handle = create_person(g->model, g->type, &body);
    if (!g->handle) return 0;
    take_person(g->handle, PLACE_OWNS);
    light_person(body_of(g->handle));
    appear_at_stop(p, g, stop, use);
    log_line("%s: model %d appears, %.0f m from the camera, and %s.", p->name, g->model, distance(camera_position(), &body), USES[use].name);
    return 1;
}

static void watch(Place *p, Guest *g) {
    if (!body_of(g->handle)) {
        free_person(g->handle);
        drop_guest(p, g);
        g->handle = 0;
        return;
    }
    if (command(IS_CHAR_DEAD, "i", g->handle)) {
        let_go(g->handle);
    } else if (!runs_away(g->handle, g->health, 0)) {
        if (g->is_clerk && game_time() >= g->hands_down && command(IS_PLAYER_TARGETTING_CHAR, "ii", 0, g->handle)) {
            command(TASK_HANDS_UP, "ii", g->handle, HANDS_UP_MS);
            g->hands_down = game_time() + HANDS_UP_MS;
        }
        if (game_time() >= g->hands_down) update_guest(p, g);
        return;
    }
    log_line("%s: model %d is dead or runs away.", p->name, g->model);
    free_person(g->handle);
    drop_guest(p, g);
    g->handle = 0;
    g->gone = 1;
}

static void disappear(Place *p, Guest *g, int may_show) {
    if (!unseen(g, position_of(body_of(g->handle)), may_show)) return;
    if (g->was_passer) { /* somebody whom the game made: he walks on, and another mod may still know him */
        become_passer(g->handle);
    } else {
        command(DELETE_CHAR, "i", g->handle);
        free_person(g->handle);
    }
    drop_guest(p, g);
    g->handle = 0;
}

/* ---------------------------------------------------------------------------------------------------------------------- all places */

static void use_animations(Place *p, int wanted) {
    if (p->has_animations == wanted) return;
    p->has_animations = wanted;
    for (int i = 0; i < p->file_count; i++) (wanted ? request_animations : release_animations)(p->files[i]);
}

float busy_now(const Place *p) {
    int day = day_of_week();
    return p->kind ? g_busy[2 * (p->kind - 1) + (day == SUNDAY || day == SATURDAY)][game_minute() / 60 % 24] : 1;
}

/* How many of its people a place has at this hour. In a lonely place, two visitors are a lot. */
static int people_at_this_hour(const Place *p) {
    int visitors = p->guest_count - p->staff;
    if (!p->kind) return p->guest_count;
    if (p->is_lonely && visitors > MOST_IN_LONELY) visitors = MOST_IN_LONELY;
    return p->staff + (int)(busy_now(p) * (float)visitors + 0.7f);
}

/* The nearest place gets all its people, then each other one gets a few, and then the rest. Return how many of our people exist or are promised to a script. */
static int share_limit(int room, int may_show) {
    int present = 0;
    for (int i = 0; i < g_near_count; i++) {
        Place *p = g_near[i];
        int in_reach = p->away < REACH && !in_cutscene(), open = people_at_this_hour(p);
        int script = p->script.size && in_reach && p->script.size <= room;
        script = ask_script(&p->script, script, may_show);
        room -= script;
        present += script;
        if (!in_reach) p->in_reach_since = 0;
        else if (!p->in_reach_since) p->in_reach_since = game_time() | 1;
        for (int k = 0; k < p->guest_count; k++) {
            Guest *g = &p->guests[k];
            if (!in_reach) g->gone = g->is_out = 0;
            if (g->handle) watch(p, g);
            present += g->handle != 0;
            g->wanted = in_reach && !g->gone && room > 0 && k < open && (i == 0 || k < A_FEW);
            room -= g->wanted;
        }
    }
    for (int i = 1; i < g_near_count; i++)
        for (int k = A_FEW; k < people_at_this_hour(g_near[i]) && room > 0; k++) {
            Guest *g = &g_near[i]->guests[k];
            g->wanted = g_near[i]->away < REACH && !in_cutscene() && !g->gone;
            room -= g->wanted;
        }
    return present;
}

/* Whether somebody walks past whom the shop can take. Those in the room are customers already. */
static int has_passer_by(const Place *p) {
    const Pool *pool = people();
    const Point door = {p->door.x, p->door.y, p->door.z + 0.5f};
    for (int i = 0; pool && i < pool->size; i++) {
        uint8_t *body = pool->things + (uint32_t)i * PERSON_SIZE;
        if (pool->flags[i] & 0x80 || !is_passer_by(body)) continue;
        const Point *at = position_of(body), chest = {at->x, at->y, at->z + 0.5f};
        if (hypotf(at->x - door.x, at->y - door.y) < p->pick_radius && fabsf(at->z - p->door.z) < 3 && !in_place_room(&p->room, at, 0) && clear_view(&chest, &door)) return 1;
    }
    return 0;
}

static void bring_passer_by(Place *p) {
    const Point *cj = player_position();
    if (!p->arrival_count || fabsf(cj->x - p->shop.x) >= NEAR_SHOP || fabsf(cj->y - p->shop.y) >= NEAR_SHOP || game_time() < p->next_passer) return;
    p->next_passer = game_time() + LOOK_FOR_PASSERS_MS;
    if (on_mission() || in_cutscene() || !free_places() || has_passer_by(p)) return;
    for (int first = rand() % p->arrival_count, i = 0; i < p->arrival_count; i++) {
        const Point *at = &p->arrivals[(first + i) % p->arrival_count], body = {at->x, at->y, at->z + 0.5f};
        if (distance(camera_position(), &body) < FAR_AWAY && visible(&body)) continue;
        command(CREATE_RANDOM_CHAR, "fff", (double)at->x, (double)at->y, (double)at->z);
        int handle = created_handle(people(), DELETE_CHAR);
        if (!body_of(handle)) return;
        command(TASK_WANDER_STANDARD, "i", handle);
        let_go(handle);
        p->next_passer = game_time() + NEXT_PASSER_MS;
        log_line("%s: somebody walks past, %.0f m from the camera.", p->name, distance(camera_position(), &body));
        return;
    }
}

/* The game puts the feet of everybody onto what is under him, also of somebody whom we have frozen. For people on a chair that is its seat, so
 * in each frame we put them back to where they sit. */
void keep_guests_on_seats(void) {
    for (int i = 0; i < g_near_count; i++) {
        Place *p = g_near[i];
        for (int k = 0; k < p->guest_count; k++) {
            Guest *g = &p->guests[k];
            uint8_t *body = g->seated && g->handle ? body_of(g->handle) : NULL;
            if (!body) continue;
            move_on_seat(p, g);
            put_exactly(body, &g->seat);
        }
        for (int k = 0; k < p->script.chair_count; k++) {
            uint8_t *body = p->script.chairs[k].handle ? body_of(p->script.chairs[k].handle) : NULL;
            if (body) put_exactly(body, &p->script.chairs[k].at);
        }
    }
}

/* A guest who is not wanted any more walks out when he can. Otherwise he disappears where nobody sees it. */
static int walks_out(const Place *p, const Guest *g) {
    return !g->is_staff && g->doing != STAYING && has_street(p) && p->away < REACH && !in_cutscene() && !on_mission();
}

/* Whether we leave a guest where he is. Who has done enough and cannot walk out makes room for somebody else, but not while CJ is in the
 * room with him. */
static int stays(const Place *p, const Guest *g) {
    if (g->done && !in_place_room(&p->room, player_position(), 1)) return 0;
    return g->wanted || walks_out(p, g);
}

/* Who comes next. When CJ comes near, the guests of this hour are there already. Later they come one at a time from the street, after a
 * pause that is longer when the place is quiet. */
static int create_one(Place *p, Guest *g, int may_show) {
    if (g->is_out && game_time() < g->next_visit) return 0;
    if (g->is_staff || !p->ways) return appear(p, g, may_show);
    int cj_inside = in_place_room(&p->room, player_position(), 1), just_came = game_time() - p->in_reach_since < FILL_MS;
    int fill = may_show || just_came || distance(camera_position(), &p->room.middle) > FAR_AWAY || (!can_come_in(p) && !cj_inside);
    if (fill) return appear_somewhere(p, g, may_show);
    if (!can_come_in(p) || on_mission() || game_time() < p->next_arrival || !come_in(p, g)) return 0;
    float busy = fmaxf(busy_now(p), 0.12f);
    p->next_arrival = game_time() + (uint32_t)((float)(SHORTEST_PAUSE_MS + rand() % LONGER_PAUSE_MS) / busy);
    return 1;
}

/* The clock of the game goes back when the player loads an older save. Then every time that we wait for is too far away. */
static void forget_times(void) {
    for (int i = 0; i < g_place_count; i++) {
        Place *p = &g_places[i];
        p->next_passer = p->next_arrival = p->in_reach_since = p->script.next_look = 0;
        for (int k = 0; k < p->guest_count; k++) p->guests[k].next_look = p->guests[k].next_visit = 0;
    }
}

void update_crowds(void) {
    static uint32_t last, arrived;
    static Point camera;
    if (!g_place_count || !player_position() || game_time() - last < EVERY_MS) return;
    if (game_time() < last) forget_times();
    last = game_time();
    if (distance(&camera, camera_position()) > JUMP) arrived = last;
    camera = *camera_position();
    int may_show = in_cutscene() || last - arrived < ARRIVAL_MS;

    find_near();
    int shooting = command(IS_CHAR_SHOOTING, "p");
    allow_tests(TESTS_IN_AN_UPDATE);
    int tested = 0;
    for (int i = 0; i < g_near_count; i++) {
        hold_on_chairs(&g_near[i]->script, shooting);
        if (!tested && g_near[i]->ways) tested = prepare_stops(g_near[i]->ways); /* one in each update, because of the many tests */
    }
    int others = other_people(), limit = most_people() - others - expected_sellers() - life_expects();
    int present = share_limit(limit, may_show);
    for (int i = g_near_count - 1; i >= 0; i--)
        for (int k = 0; k < g_near[i]->guest_count; k++) {
            Guest *g = &g_near[i]->guests[k];
            if (!g->handle || stays(g_near[i], g)) continue;
            disappear(g_near[i], g, may_show);
            present -= !g->handle;
        }
    int created = 0;
    for (int i = 0; i < g_near_count; i++) {
        Place *p = g_near[i];
        bring_passer_by(p);
        int wanted = 0;
        for (int k = 0; k < p->guest_count; k++) wanted |= p->guests[k].wanted || p->guests[k].handle;
        use_animations(p, wanted);
        if (wanted && !p->next_arrival) p->next_arrival = game_time() + 3000 + (uint32_t)(rand() % 15000);
        /* Only one at a time, so that people with the same animation do not move in step. */
        for (int k = 0; k < p->guest_count && !created && present < limit && free_places() > 0; k++)
            if (p->guests[k].wanted && !p->guests[k].handle) created = create_one(p, &p->guests[k], may_show);
    }
}

/* ------------------------------------------------------------------------------------------------------------------------- the settings */

/* The point 0.8 m inside the door or window that is nearest to the point before the door of a shop. */
static int inside_of_door(const Place *p, Point *inside) {
    int best = -1;
    float nearest = 3;
    for (int i = 0; i < p->room.opening_count; i++) {
        float d = hypotf(p->room.openings[i].x - p->door.x, p->room.openings[i].y - p->door.y);
        if (d < nearest && p->room.openings[i].half_width > 0.35f) { nearest = d; best = i; }
    }
    if (best < 0) return 0;
    const Opening *o = &p->room.openings[best];
    *inside = (Point){o->x - o->out_x * (o->depth + 0.8f), o->y - o->out_y * (o->depth + 0.8f), p->door.z};
    return 1;
}

/* The ways: from the settings of the guests, of a home with the same name, and of the shop. */
static const char *read_ways(const char *path, Place *p, Point (*ways)[MOST_PATH], const int *way_counts) {
    Ways *w = p->ways = new_list(1, sizeof *p->ways);
    w->is_bar = p->kind == NIGHTLIFE;
    for (int k = 0; k < p->guest_count; k++) {
        Guest *g = &p->guests[k];
        g->is_staff = k < p->staff;
        g->stop = -1;
        add_stop(w, &g->at, g->heading, g->file, g->motion, g->is_held, k, g->is_staff ? k : -1);
        if (g->is_staff) w->stops[k].taken = k + 1;
    }
    for (int k = 0; k < p->guest_count; k++)
        if (way_counts[k]) add_guest_way(w, k, ways[k], way_counts[k]);
    const char *wrong = add_home_ways(w, path, p->name);
    if (wrong) return wrong;
    Point inside;
    if (p->pick_radius > 0 && inside_of_door(p, &inside)) {
        add_door(w, &p->door, &inside);
        for (int i = 0; i < p->arrival_count; i++) add_node(w, &p->arrivals[i], 1);
    }
    add_place_files(p);
    return NULL;
}

/* Returns the first setting that we cannot read, or NULL. */
static const char *read_place(const char *path, const char *section, Place *p) {
    char line[160];
    Point ways[MOST_IN_PLACE][MOST_PATH];
    int way_counts[MOST_IN_PLACE] = {0};
    if (!read_numbered(path, section, "Name", 0, p->name, sizeof p->name)) return "Name";
    const char *wrong = read_place_room(path, section, &p->room);
    if (wrong) return wrong;
    while (read_numbered(path, section, "Guest", p->guest_count + 1, line, sizeof line)) {
        if (p->guest_count == MOST_IN_PLACE) return "Guest";
        Guest *g = &p->guests[p->guest_count++];
        int parts = sscanf(line, "%d , %d , %d , %f , %f , %f , %f , %15[^, ] , %23[^, ] , %d", &g->model, &g->type, &g->is_clerk, &g->at.x, &g->at.y, &g->at.z, &g->heading, g->file, g->motion, &g->is_held);
        if (parts != 7 && parts != 9 && parts != 10) return "Guest";
        char way[512], *rest = NULL;
        if (!read_numbered(path, section, "GuestWay", p->guest_count, way, sizeof way)) continue;
        float *to = &ways[p->guest_count - 1][0].x;
        int numbers = 0;
        for (char *part = strtok_s(way, ",", &rest); part && numbers < 3 * MOST_PATH; part = strtok_s(NULL, ",", &rest)) to[numbers++] = (float)atof(part);
        if (numbers % 3 || !numbers) return "GuestWay"; /* one point: he stands next to the door to the street */
        way_counts[p->guest_count - 1] = numbers / 3;
    }
    p->kind = read_number(section, "Busy", 0, path);
    p->staff = read_number(section, "Staff", 0, path);
    p->is_lonely = read_number(section, "Lonely", 0, path);
    if (p->kind < 0 || p->kind > MOST_KINDS || p->staff < 0 || p->staff > p->guest_count) return "Busy";
    if (read_numbered(path, section, "Script", 0, line, sizeof line)) {
        OwnScript *s = &p->script;
        if (sscanf(line, "%7[^, ] , %d", s->name, &s->size) != 2) return "Script";
        while (read_numbered(path, section, "ScriptSpot", s->spot_count + 1, line, sizeof line)) {
            if (s->spot_count == MOST_IN_PLACE) return "ScriptSpot";
            Point *at = &s->spots[s->spot_count++];
            if (sscanf(line, "%f , %f , %f", &at->x, &at->y, &at->z) != 3) return "ScriptSpot";
        }
        while (read_numbered(path, section, "ScriptSeat", s->chair_count + 1, line, sizeof line)) {
            if (s->chair_count == MOST_IN_PLACE) return "ScriptSeat";
            Point *at = &s->chairs[s->chair_count++].at;
            if (sscanf(line, "%f , %f , %f", &at->x, &at->y, &at->z) != 3) return "ScriptSeat";
        }
    }
    if (read_numbered(path, section, "Shop", 0, line, sizeof line)
        && sscanf(line, "%f , %f , %f , %f , %f , %f", &p->shop.x, &p->shop.y, &p->door.x, &p->door.y, &p->door.z, &p->pick_radius) != 6) return "Shop";
    if (read_numbered(path, section, "Sellers", 0, line, sizeof line) && sscanf(line, "%d , %f , %f", &p->sellers, &p->counter.x, &p->counter.y) != 3) return "Sellers";
    while (read_numbered(path, section, "Arrival", p->arrival_count + 1, line, sizeof line)) {
        if (p->arrival_count == MOST_ARRIVALS) return "Arrival";
        Point *at = &p->arrivals[p->arrival_count++];
        if (sscanf(line, "%f , %f , %f", &at->x, &at->y, &at->z) != 3) return "Arrival";
    }
    return p->guest_count ? read_ways(path, p, ways, way_counts) : NULL;
}

/* How far from the middle of the room something of the place can matter. */
static float reach_around(const Place *p) {
    float most = hypotf(p->room.half_width, p->room.half_depth);
    for (int i = 0; i < p->room.opening_count; i++) most = fmaxf(most, hypotf(p->room.openings[i].x - p->room.middle.x, p->room.openings[i].y - p->room.middle.y));
    if (p->arrival_count) most = fmaxf(most, hypotf(p->shop.x - p->room.middle.x, p->shop.y - p->room.middle.y));
    if (p->sellers) most = fmaxf(most, hypotf(p->counter.x - p->room.middle.x, p->counter.y - p->room.middle.y) + SELLERS_SOON - REACH - KEEP);
    return most + REACH + KEEP;
}

void read_crowds(const char *path) {
    char section[16];
    if (!read_number("General", "People", 1, path)) return;
    read_passers(path);
    read_visits(path);
    for (int i = 0; i < 2 * MOST_KINDS; i++) {
        char line[200], *rest = NULL;
        if (!read_numbered(path, "General", "Busy", i + 1, line, sizeof line)) break;
        int hour = 0;
        for (char *part = strtok_s(line, ",", &rest); part && hour < 24; part = strtok_s(NULL, ",", &rest)) g_busy[i][hour++] = (float)atof(part);
    }
    int last = last_section(path, "Place");
    g_place_count = 0;
    g_places = new_list(last, sizeof *g_places);
    g_near = new_list(last, sizeof *g_near);
    for (int i = 1; i <= last; i++) {
        snprintf(section, sizeof section, "Place%d", i);
        if (!has_section(path, section)) continue;
        Place *p = &g_places[g_place_count];
        memset(p, 0, sizeof *p);
        const char *wrong = read_place(path, section, p);
        if (wrong) log_line("We cannot read %s in [%s].", wrong, section);
        else {
            add_place_room(&p->room);
            p->around = reach_around(p);
            g_place_count++;
        }
    }
}

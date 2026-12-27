/* What the staff and the guests of a place do. A guest comes in from the street through a door, goes to a thing that he wants, uses it,
 * goes on to another one or out again, and on the street he is a passer-by like everybody else. What he wants is his own small table of
 * needs and mood (choice.c). Who works there stays, does his work, and turns to a guest at the counter or to CJ.
 *
 * Every person here belongs to his place alone (owner.c), and every command for him follows a test of his handle. */

#include "place.h"
#include "owner.h"
#include "passer.h"
#include "person.h"
#include "settings.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define PASSED 0.45f      /* metres from a point of a way to go on to the next */
#define AT_THE_END 0.3f
#define WAY_STUCK_MS 6000
#define TURN_MS 900
#define AT_ONCE 1000.0    /* a change of the animation without a blend */
#define BLEND 4.0
#define MOST_THINGS 4     /* things that a guest uses in one visit, at most */
#define MOST_USES 16      /* of one kind of thing */
#define TALK_NEAR 3.0f    /* metres between two guests who talk */
#define CJ_AT_COUNTER 1.1f
#define CJ_BEFORE_STAFF 2.2f
#define FAR_AWAY 50.0f
#define NEIGHBOURS 1500.0f /* metres to the places whose guests also come here */
#define HOLD_MS 1000      /* a clip that plays once stays at its end for this long, until we start the next one */

static int g_walk_in = 1;

void read_visits(const char *path) { g_walk_in = read_number("General", "Visits", 1, path); }

/* Motions that look right in the same place, because the body has the same position in all of them. Somebody with one of them changes to
 * another from time to time. Those who `walk` also go on errands. For who has no thing of his own to use. */
#define MORE_ANIMATIONS "MISC"
static const struct { int walk; MotionName motions[8]; } FAMILIES[] = {
    {1, {{"COP_AMBIENT", "Coplook_loop"}, {"COP_AMBIENT", "Coplook_think"}, {"COP_AMBIENT", "Coplook_nod"}, {"COP_AMBIENT", "Coplook_shake"}, {"COP_AMBIENT", "Coplook_watch"}}},
    {1, {{"COP_AMBIENT", "Copbrowse_loop"}, {"COP_AMBIENT", "Copbrowse_nod"}, {"COP_AMBIENT", "Copbrowse_shake"}}},
    {0, {{"INT_OFFICE", "OFF_Sit_Drink"}, {"INT_OFFICE", "OFF_Sit_Read"}, {"INT_OFFICE", "OFF_Sit_Idle_Loop"}}},
    {0, {{"INT_OFFICE", "OFF_Sit_Bored_Loop"}, {"INT_OFFICE", "OFF_Sit_Watch"}, {"INT_OFFICE", "OFF_Sit_Idle_Loop"}}},
    {0, {{"FOOD", "FF_Sit_Eat1"}, {"FOOD", "FF_Sit_Eat2"}, {"FOOD", "FF_Sit_Eat3"}, {"FOOD", "FF_Sit_Look"}, {"FOOD", "FF_Sit_Loop"}}},
    {0, {{"PED", "SEAT_idle"}, {"MISC", "SEAT_LR"}, {"MISC", "SEAT_watch"}, {"MISC", "Seat_talk_01"}, {"MISC", "Seat_talk_02"}}},
    {1, {{"INT_SHOP", "shop_loop"}, {"INT_SHOP", "shop_lookA"}, {"INT_SHOP", "shop_lookB"}}},
    {0, {{"BAR", "BARman_idle"}, {"BAR", "Barserve_glass"}, {"BAR", "Barserve_bottle"}}},
    {0, {{"BAR", "Barserve_loop"}, {"BAR", "Barserve_order"}}},
    {0, {{"GANGS", "prtial_gngtlkA"}, {"GANGS", "prtial_gngtlkB"}, {"GANGS", "prtial_gngtlkC"}, {"GANGS", "prtial_gngtlkD"}, {"GANGS", "prtial_gngtlkE"}, {"GANGS", "prtial_gngtlkF"}, {"GANGS", "prtial_gngtlkG"}}},
    {1, {{"PED", "IDLE_chat"}, {"PED", "IDLE_stance"}}},
    {1, {{"PED", "XPRESSscratch"}, {"PED", "IDLE_stance"}}},
    {1, {{"ON_LOOKERS", "lkaround_loop"}}},
    {1, {{"DEALER", "DEALER_IDLE"}}},
    {1, {{"BAR", "dnk_stndM_loop"}}},
};
#define FAMILY_COUNT (int)(sizeof FAMILIES / sizeof *FAMILIES)
#define MOST_MOTIONS (int)(sizeof FAMILIES->motions / sizeof *FAMILIES->motions)

static int family_of(const char *file, const char *name) {
    for (int i = 0; i < FAMILY_COUNT; i++)
        for (int k = 0; k < MOST_MOTIONS && FAMILIES[i].motions[k].name; k++)
            if (!_stricmp(FAMILIES[i].motions[k].file, file) && !_stricmp(FAMILIES[i].motions[k].name, name)) return i;
    return -1;
}

static int number_of(const Place *p, const Guest *g) { return (int)(g - p->guests); }
static Stop *stop_of(const Place *p, const Guest *g) { return p->ways && g->stop >= 0 ? &p->ways->stops[g->stop] : NULL; }
static Point *body_point(const Guest *g) { return position_of(body_of(g->handle)); }

/* ------------------------------------------------------------------------------------------------------------------- animations */

static void add_file(Place *p, const char *file) {
    if (!file || !*file || !_stricmp(file, "PED")) return;
    for (int i = 0; i < p->file_count; i++)
        if (!_stricmp(p->files[i], file)) return;
    if (p->file_count < MOST_FILES) p->files[p->file_count++] = file;
}

static void add_use_files(Place *p, const Use *u) {
    add_file(p, u->first.file);
    add_file(p, u->last.file);
    for (int i = 0; i < MOST_LOOPS && u->loops[i].name; i++) add_file(p, u->loops[i].file);
}

void add_place_files(Place *p) {
    add_file(p, ERRAND_ANIMATIONS);
    add_file(p, KNEELING_ANIMATIONS);
    add_file(p, MORE_ANIMATIONS);
    for (int i = 0; i < p->guest_count; i++) add_file(p, p->guests[i].file);
    int serves = 0;
    for (int s = 0; p->ways && s < p->ways->stop_count; s++) {
        const Stop *stop = &p->ways->stops[s];
        serves |= stop->kind == TILL;
        for (int u = 0; u < USE_COUNT; u++)
            if (USES[u].kind == stop->kind && use_fits(u, stop->file, p->ways->is_bar)) add_use_files(p, &USES[u]);
    }
    for (int u = 0; serves && u < USE_COUNT; u++)
        if (USES[u].kind == COUNTER || USES[u].kind == BAR) add_use_files(p, &USES[u]);
    for (int i = 0; i < TALK_COUNT; i++) add_file(p, TALK_CLIPS[i].file);
    for (int i = 0; i < LISTEN_COUNT; i++) add_file(p, LISTEN_CLIPS[i].file);
    for (int i = 0; serves && i < SERVE_COUNT; i++) add_file(p, SERVE_CLIPS[i].file);
}

static void play_clip(const Guest *g, const Clip *c, int loop, double blend) {
    c = for_person(c, g->type == 5);
    if (!has_animations(c->file)) return;
    if (loop) command(TASK_PLAY_ANIM_ALWAYS, "issfiiiii", g->handle, c->name, c->file, blend, 1, 0, 0, 0, -1);
    else command(TASK_PLAY_ANIM, "issfiiiii", g->handle, c->name, c->file, blend, 0, 0, 0, 1, c->ms + HOLD_MS);
}

static void play_motion(const Guest *g) {
    if (g->now.name && has_animations(g->now.file)) command(TASK_PLAY_ANIM_ALWAYS, "issfiiiii", g->handle, g->now.name, g->now.file, 4.0, 1, 0, 0, 0, -1);
}

static void turn_to(const Guest *g, float heading) { command(TASK_ACHIEVE_HEADING, "if", g->handle, (double)heading); }

/* -------------------------------------------------------------------------------------------------------- staying at one spot */

/* Somebody who has no thing to use changes his motion from time to time, and goes on short errands. */
static void keep_busy(Guest *g) {
    if (g->errand.stage != NO_ERRAND) {
        if (update_errand(&g->errand, g->handle)) return;
        play_motion(g);
    }
    if (game_time() < g->next_change) return;
    if (!g->is_clerk && g->family >= 0 && FAMILIES[g->family].walk) {
        if (start_errand(&g->errand, g->handle, g->heading)) {
            g->next_change = game_time() + 12000 + (uint32_t)(rand() % 20000);
            return;
        }
        if (++g->tries % 8) {
            g->next_change = game_time() + 600;
            return;
        }
    }
    g->next_change = game_time() + 8000 + (uint32_t)(rand() % 15000);
    if (g->family < 0) return;
    int count = 0;
    while (count < MOST_MOTIONS && FAMILIES[g->family].motions[count].name) count++;
    const MotionName *next = &FAMILIES[g->family].motions[rand() % count];
    if (!has_animations(next->file) || next->name == g->now.name) return;
    g->now = *next;
    play_motion(g);
}

void start_guest(Place *p, Guest *g) {
    (void)p;
    g->health = health_of(g->handle);
    g->hands_down = 0;
    g->errand.stage = NO_ERRAND;
    g->family = family_of(g->file, g->motion);
    g->now = g->motion[0] ? (MotionName){g->file, g->motion} : (MotionName){NULL, NULL};
    g->next_change = game_time() + 3000 + (uint32_t)(rand() % 12000);
    g->doing = STAYING;
    g->seated = 0;
    g->seat = g->at;
    g->partner = g->serves = 0;
    g->use = -1;
    g->is_out = g->done = 0;
    g->after = ABSENT;
    if (g->is_staff) {
        g->stop = number_of(p, g);
        if (g->mind.minute == 0 && g->mind.last[0] == 0) new_mind(&g->mind);
        g->until = game_time() + 4000 + (uint32_t)(rand() % 8000);
    } else g->stop = -1;
}

/* --------------------------------------------------------------------------------------------------------------- what he uses */

static int fits(const Ways *w, const Stop *s, int use, int staff) {
    return USES[use].kind == s->kind && (USES[use].staff < 0 || USES[use].staff == staff) && use_fits(use, s->file, w->is_bar);
}

static int may_be_reached(const Stop *s) { return s->seated != 2 && !s->no_way_in; }

/* The free stops and what a guest can do there. walking: he comes there on foot. */
static int options(const Place *p, const Guest *g, int walking, int *stops, int *uses, float (*gives)[NEED_COUNT], int most) {
    int n = 0;
    const Ways *w = p->ways;
    for (int s = 0; w && s < w->stop_count; s++) {
        const Stop *stop = &w->stops[s];
        if (stop->taken || s == g->stop || (stop->guest >= 0 && stop->guest < p->staff)) continue;
        if (walking && !may_be_reached(stop)) continue;
        for (int u = 0; u < USE_COUNT && n < most; u++) {
            if (!fits(w, stop, u, 0)) continue;
            stops[n] = s;
            uses[n] = u;
            memcpy(gives[n], USES[u].gives, sizeof gives[n]);
            n++;
        }
    }
    return n;
}

static int choose_stop(const Place *p, const Guest *g, int walking, int *use) {
    int stops[96], uses[96];
    float gives[96][NEED_COUNT];
    int n = options(p, g, walking, stops, uses, gives, 96);
    int i = choose_action(&g->mind, uses, (const float (*)[NEED_COUNT])gives, n);
    if (i < 0) return -1;
    *use = uses[i];
    return stops[i];
}

int choose_first(Place *p, Guest *g, int walking, int *use) {
    if (!g_walk_in || !p->ways) return -1;
    new_mind(&g->mind);
    grow_needs(&g->mind, game_minute());
    g->actions = 0;
    g->stop = -1;
    const Stop *own = &p->ways->stops[number_of(p, g)];
    if (!walking && own->kind == NO_THING && !own->taken && rand() % 2) return -1; /* his own seat, on which only he knows how to sit */
    return choose_stop(p, g, walking, use);
}

static void hold_on_seat(Guest *g, const Stop *s, const Clip *c) {
    float a = s->heading * 0.0174532925f;
    g->seat = (Point){s->at.x + sinf(a) * c->ahead, s->at.y - cosf(a) * c->ahead, s->hips - c->hips};
    g->seated = 1;
    command(FREEZE_CHAR_POSITION, "ii", g->handle, 1);
    *body_point(g) = g->seat;
    command(SET_CHAR_HEADING, "if", g->handle, (double)s->heading);
}

static void hold_before_seat(Guest *g, const Stop *s) {
    g->seat = s->stand;
    g->seated = 1;
    command(FREEZE_CHAR_POSITION, "ii", g->handle, 1);
    *body_point(g) = g->seat;
}

/* While somebody sits down or gets up, his body has to rise or sink a little. We move it in each frame, so that nobody sees steps. */
void move_on_seat(const Place *p, Guest *g) {
    const Stop *s = stop_of(p, g);
    float passed = (float)(game_time() - g->since);
    if (g->doing == SITTING_DOWN) g->seat.z = s->stand.z + s->up * fminf(passed / (float)s->way->in.ms, 1);
    if (g->doing == STANDING_UP) g->seat.z = g->getting_up.z + g->lift * fmaxf(1 - passed / (float)(g->clip_ends - g->since), 0);
}

static void let_stand(Guest *g) {
    g->seated = 0;
    command(FREEZE_CHAR_POSITION, "ii", g->handle, 0);
}

static void next_loop(Guest *g, double blend) {
    const Use *u = &USES[g->use];
    int count = 0;
    while (count < MOST_LOOPS && u->loops[count].name) count++;
    int k = rand() % count;
    if (count > 1 && k == g->last_clip) k = (k + 1) % count;
    g->last_clip = k;
    play_clip(g, &u->loops[k], 1, blend);
    g->clip_ends = game_time() + (uint32_t)(u->loops[k].ms * (1 + rand() % 3));
}

/* Who works behind the counter turns to the guest and serves him. Somebody on a seat or on an errand does not. */
static void call_staff(Place *p, Guest *guest) {
    const Stop *s = stop_of(p, guest);
    if (!s || s->staff < 0) return;
    Guest *staff = &p->guests[s->staff];
    if (!staff->handle || !body_of(staff->handle) || staff->is_held || staff->errand.stage != NO_ERRAND || staff->doing == SERVING) return;
    staff->serves = number_of(p, guest) + 1;
    staff->doing = SERVING;
    staff->since = game_time();
    staff->clip_ends = game_time() + TURN_MS;
    turn_to(staff, heading_to(body_point(staff), body_point(guest)));
}

static void stop_serving(Place *p, const Guest *guest) {
    for (int i = 0; i < p->staff; i++) {
        Guest *staff = &p->guests[i];
        if (staff->serves != number_of(p, guest) + 1) continue;
        staff->serves = 0;
        if (!staff->handle || !body_of(staff->handle)) continue;
        staff->doing = BACK_TO_WORK;
        staff->since = game_time();
        turn_to(staff, staff->heading);
    }
}

static void start_use(Place *p, Guest *g, int use, double blend) {
    const Stop *s = stop_of(p, g);
    const Use *u = &USES[use];
    g->use = use;
    g->doing = USING;
    g->last_clip = -1;
    g->in_last = 0;
    g->until = game_time() + (uint32_t)stay_seconds(&g->mind, u->least, u->most) * 1000;
    if (s->seated) hold_on_seat(g, s, &u->loops[0]);
    g->in_first = u->first.name != NULL;
    if (g->in_first) {
        play_clip(g, &u->first, 0, blend);
        g->clip_ends = game_time() + (uint32_t)u->first.ms;
    } else next_loop(g, blend);
    if (u->serve) call_staff(p, g);
    log_line("%s: model %d %s.", p->name, g->model, u->name);
}

void appear_at_stop(Place *p, Guest *g, int stop, int use) {
    start_guest(p, g);
    g->stop = stop;
    p->ways->stops[stop].taken = number_of(p, g) + 1;
    const Stop *s = &p->ways->stops[stop];
    if (!s->seated) command(SET_CHAR_HEADING, "if", g->handle, (double)s->heading);
    start_use(p, g, use, AT_ONCE);
}

/* ------------------------------------------------------------------------------------------------------------------ walking */

static void walk_to_step(Guest *g) {
    const Point *to = &g->path[g->step];
    command(TASK_GO_STRAIGHT_TO_COORD, "ifffii", g->handle, (double)to->x, (double)to->y, (double)to->z, WALK, NEVER_WARP);
    g->best = 1e9f;
    g->moved = game_time();
}

static void start_walk(Guest *g, Doing doing) {
    g->doing = doing;
    g->step = 0;
    command(CLEAR_CHAR_TASKS, "i", g->handle);
    walk_to_step(g);
}

/* Returns 1 at the end of the path. */
static int walk_path(Place *p, Guest *g) {
    const Point *here = body_point(g), *to = &g->path[g->step];
    int last = g->step == g->path_count - 1;
    float left = hypotf(to->x - here->x, to->y - here->y);
    if (left < g->best - 0.1f) {
        g->best = left;
        g->moved = game_time();
    }
    if (left > (last ? AT_THE_END : PASSED)) {
        if (game_time() - g->moved < WAY_STUCK_MS) {
            command(GET_SCRIPT_TASK_STATUS, "ii", g->handle, TASK_GO_STRAIGHT_TO_COORD);
            if (results[0] == TASK_FINISHED) walk_to_step(g); /* something interrupted him */
            return 0;
        }
        if (!visible(here) && !visible(to)) {
            log_line("%s: model %d is stuck at %.1f %.1f, so we put him at his next point.", p->name, g->model, here->x, here->y);
            *body_point(g) = *to;
        } else {
            walk_to_step(g);
            return 0;
        }
    }
    if (last) return 1;
    g->step++;
    walk_to_step(g);
    return 0;
}

static void release_stop(Place *p, Guest *g) {
    Stop *s = stop_of(p, g);
    if (s && s->taken == number_of(p, g) + 1) s->taken = 0;
}

static void end_talk(Place *p, Guest *g);

void drop_guest(Place *p, Guest *g) {
    stop_serving(p, g);
    if (g->partner) end_talk(p, g);
    if (!g->is_staff) release_stop(p, g);
    for (int i = 0; i < p->staff; i++)
        if (p->guests[i].serves == number_of(p, g) + 1) p->guests[i].serves = 0;
    g->seated = 0;
    g->doing = ABSENT;
    g->was_passer = 0;
}

int is_twin(const Place *p, const Guest *g, int model) {
    for (int i = 0; i < p->guest_count; i++)
        if (&p->guests[i] != g && p->guests[i].handle && p->guests[i].model == model) return 1;
    return 0;
}

int new_model(const Place *here, const Guest *g) {
    int count, found = 0, model = 0;
    const Place *places = crowd_places(&count);
    for (int i = 0; i < count; i++) {
        const Place *p = &places[i];
        if (hypotf(p->room.middle.x - here->room.middle.x, p->room.middle.y - here->room.middle.y) > NEIGHBOURS) continue;
        for (int k = p->staff; k < p->guest_count; k++) {
            const Guest *other = &p->guests[k];
            if (other->type != g->type || other->model == g->model || is_twin(here, g, other->model)) continue;
            if (rand() % ++found == 0) model = other->model; /* each one has the same chance */
        }
    }
    return model ? model : is_twin(here, g, g->model) ? 0 : g->model;
}

int has_street(const Place *p) {
    for (int i = 0; p->ways && i < p->ways->node_count; i++)
        if (p->ways->outside[i]) return 1;
    return 0;
}

int can_come_in(const Place *p) {
    if (!has_street(p)) return 0;
    if (!p->ways->ready) return 1;
    for (int i = p->staff; i < p->ways->stop_count; i++)
        if (p->ways->stops[i].kind != NO_THING && may_be_reached(&p->ways->stops[i])) return 1;
    return 0;
}

/* A guest comes in from the street: from a point there that the camera does not see, or as a passer-by who walks past the door. */
int come_in(Place *p, Guest *g) {
    Ways *w = p->ways;
    int use, stop = g_walk_in && w->ready ? choose_first(p, g, 1, &use) : -1;
    if (stop < 0) return 0;
    int first = rand() % w->node_count, ways = 0;
    for (int i = 0; i < w->node_count; i++) {
        int node = (first + i) % w->node_count;
        if (!w->outside[node]) continue;
        int count = find_path(w, node, stop_vertex(w, stop), g->path, MOST_PATH - 1, NULL);
        if (count < 0) return 0; /* tests are still missing */
        if (!count) continue;
        ways++;
        g->path_count = count;
        int model, passer = passer_now() ? find_passer_by(&w->nodes[node], &model) : 0;
        if (passer && !is_twin(p, g, model) && take_passer_by(passer, &g->type)) {
            g->model = model;
            memmove(g->path + 1, g->path, sizeof *g->path * (size_t)g->path_count++);
            g->path[0] = w->nodes[node];
            g->handle = passer;
        } else {
            const Point *from = &w->nodes[node];
            if (distance(camera_position(), from) < FAR_AWAY && visible(from)) continue;
            passer = 0;
            /* The game may still have to load his model, so we keep our choice until he is here. */
            if (g->next_model && is_twin(p, g, g->next_model)) {
                command(RELEASE_MODEL, "i", g->next_model);
                g->next_model = 0;
            }
            if (!g->next_model) g->next_model = new_model(p, g);
            if (g->next_model) g->handle = create_person(g->next_model, g->type, from);
            if (!g->handle) return 0;
            g->model = g->next_model;
            g->next_model = 0;
            take_person(g->handle, PLACE_OWNS);
        }
        Mind mind = g->mind;
        start_guest(p, g);
        g->mind = mind;
        g->was_passer = passer != 0;
        g->stop = stop;
        g->use = use;
        w->stops[stop].taken = number_of(p, g) + 1;
        start_walk(g, COMING);
        log_line("%s: model %d %s, to the %s.", p->name, g->model, passer ? "walks past and goes in" : "comes in", KIND_NAMES[w->stops[stop].kind]);
        return 1;
    }
    if (!ways) {
        w->stops[stop].no_way_in = 1;
        log_line("%s: there is no way from the street to the %s at %.1f %.1f.", p->name, KIND_NAMES[w->stops[stop].kind], w->stops[stop].at.x, w->stops[stop].at.y);
    }
    return 0;
}

/* He leaves his thing for the way in g->path: to the thing `stop`, or out to the street when `stop` is -1. */
static void go_from_thing(Place *p, Guest *g, int stop, int use) {
    const Stop *old = stop_of(p, g);
    Doing next = stop < 0 ? LEAVING : MOVING_ON;
    release_stop(p, g);
    stop_serving(p, g);
    g->stop = stop;
    if (stop >= 0) {
        g->use = use;
        p->ways->stops[stop].taken = number_of(p, g) + 1;
    }
    log_line("%s: model %d %s.", p->name, g->model, stop < 0 ? "goes out to the street" : "goes to another thing");
    if (!old->seated) {
        start_walk(g, next);
        return;
    }
    const SeatWay *way = old->way;
    g->getting_up = old->off;
    g->lift = old->hips - way->out.hips - old->off.z;
    g->heading_up = old->heading + way->turned;
    g->seat = (Point){old->off.x, old->off.y, old->off.z + g->lift};
    *body_point(g) = g->seat;
    play_clip(g, &way->out, 0, AT_ONCE);
    g->doing = STANDING_UP;
    g->since = game_time();
    g->clip_ends = g->since + (uint32_t)way->out.ms;
    g->after = next;
}

static int go_out(Place *p, Guest *g) {
    if (on_mission()) return 0;
    int count = find_path(p->ways, stop_vertex(p->ways, g->stop), -1, g->path, MOST_PATH, NULL);
    if (count <= 0) return 0;
    g->path_count = count;
    go_from_thing(p, g, -1, -1);
    return 1;
}

static int go_to_another(Place *p, Guest *g) {
    int use, stop = choose_stop(p, g, 1, &use);
    if (stop < 0) return 0;
    int count = find_path(p->ways, stop_vertex(p->ways, g->stop), stop_vertex(p->ways, stop), g->path, MOST_PATH, NULL);
    if (count <= 0) return 0;
    g->path_count = count;
    go_from_thing(p, g, stop, use);
    return 1;
}

/* After a thing: another one, or out to the street. When there is no way to the one, he tries the other. */
static int go_on(Place *p, Guest *g) {
    if (stop_of(p, g)->seated == 2) return 0; /* there is no free floor on which he could get up */
    if (!g->wanted || g->actions >= MOST_THINGS || wants_to_go(&g->mind, g->actions)) return go_out(p, g) || go_to_another(p, g);
    return go_to_another(p, g) || go_out(p, g);
}

/* He does something else at the same thing. On a seat, only what has the same place for the body, so that he does not jump. */
static void do_something_else_here(Place *p, Guest *g) {
    int uses[MOST_USES], n = 0;
    float gives[MOST_USES][NEED_COUNT];
    const Stop *s = stop_of(p, g);
    for (int u = 0; u < USE_COUNT && n < MOST_USES; u++) {
        if (!fits(p->ways, s, u, 0) || USES[u].loops[0].hips != USES[g->use].loops[0].hips) continue;
        memcpy(gives[n], USES[u].gives, sizeof gives[n]);
        uses[n++] = u;
    }
    int i = choose_action(&g->mind, uses, (const float (*)[NEED_COUNT])gives, n);
    start_use(p, g, i < 0 ? g->use : uses[i], BLEND);
}

static void finish_use(Place *p, Guest *g) {
    did_action(&g->mind, g->use, USES[g->use].gives);
    g->actions++;
    grow_needs(&g->mind, game_minute());
    if (go_on(p, g)) return;
    /* Nothing else is free, or the way is not tested yet. Who can never walk away disappears where nobody sees it. */
    if (!g->wanted || (stop_of(p, g)->seated == 2 && (g->actions >= 2 || wants_to_go(&g->mind, g->actions)))) g->done = 1;
    do_something_else_here(p, g);
}

/* ---------------------------------------------------------------------------------------------------------------------- talking */

static void end_talk(Place *p, Guest *g) {
    Guest *other = g->partner ? &p->guests[g->partner - 1] : NULL;
    g->partner = 0;
    if (other && other->partner == number_of(p, g) + 1) {
        other->partner = 0;
        if (other->handle && body_of(other->handle) && other->doing == TALKING) {
            other->doing = USING;
            other->clip_ends = game_time();
        }
    }
}

/* Somebody who wants company and stands near another guest who stands starts to talk with him. */
static void maybe_talk(Place *p, Guest *g) {
    if (g->seated || g->partner || g->in_first || g->in_last || g->mind.need[COMPANY] < 0.35f || rand() % 4) return;
    for (int i = p->staff; i < p->guest_count; i++) {
        Guest *o = &p->guests[i];
        if (o == g || !o->handle || !body_of(o->handle) || o->doing != USING || o->seated || o->partner || o->in_first || o->in_last) continue;
        const Point *a = body_point(g), *b = body_point(o);
        if (hypotf(a->x - b->x, a->y - b->y) > TALK_NEAR || fabsf(a->z - b->z) > 0.5f) continue;
        g->partner = i + 1;
        o->partner = number_of(p, g) + 1;
        g->talks = o->talks = 2 + rand() % 4;
        g->speaks = 1;
        o->speaks = 0;
        g->doing = o->doing = TALKING;
        g->since = o->since = game_time();
        g->clip_ends = o->clip_ends = game_time() + TURN_MS;
        turn_to(g, heading_to(a, b));
        turn_to(o, heading_to(b, a));
        log_line("%s: model %d and model %d talk.", p->name, g->model, o->model);
        return;
    }
}

/* The one of the two with the lower number leads: one talks, the other listens, then the other answers. */
static void update_talk(Place *p, Guest *g) {
    Guest *o = g->partner ? &p->guests[g->partner - 1] : NULL;
    if (!o || !o->handle || !body_of(o->handle) || o->partner != number_of(p, g) + 1) {
        end_talk(p, g);
        g->doing = USING;
        g->clip_ends = game_time();
        return;
    }
    if (o < g || game_time() < g->clip_ends) return;
    if (g->talks-- <= 0) {
        const Clip *end = &END_TALK_CLIPS[rand() % END_TALK_COUNT];
        play_clip(g, end, 0, BLEND);
        play_clip(o, &END_TALK_CLIPS[rand() % END_TALK_COUNT], 0, BLEND);
        uint32_t talked = game_time() - g->since + (uint32_t)end->ms;
        float company[NEED_COUNT] = {0, 0, 0, 0, 1, 0};
        did_action(&g->mind, -2, company);
        did_action(&o->mind, -2, company);
        g->until += talked;
        o->until += talked;
        end_talk(p, g);
        g->doing = o->doing = USING;
        g->clip_ends = o->clip_ends = game_time() + (uint32_t)end->ms;
        return;
    }
    Guest *speaker = g->speaks ? g : o, *listener = g->speaks ? o : g;
    const Clip *talk = &TALK_CLIPS[rand() % TALK_COUNT];
    play_clip(speaker, talk, 0, BLEND);
    play_clip(listener, &LISTEN_CLIPS[rand() % LISTEN_COUNT], 1, BLEND);
    g->clip_ends = game_time() + (uint32_t)talk->ms;
    g->speaks = !g->speaks;
    o->speaks = !o->speaks;
}

/* ------------------------------------------------------------------------------------------------------------------------- staff */

static int cj_at_counter(const Place *p, const Guest *g) {
    const Point *cj = player_position(), *me = body_point(g);
    if (!in_place_room(&p->room, cj, 0.5f) || fabsf(cj->z - me->z) > 1.2f) return 0;
    for (int s = 0; p->ways && s < p->ways->stop_count; s++) {
        const Stop *stop = &p->ways->stops[s];
        if (stop->guest < 0 && stop->staff == number_of(p, g)) return hypotf(cj->x - stop->at.x, cj->y - stop->at.y) < CJ_AT_COUNTER;
    }
    float a = g->heading * 0.0174532925f, x = cj->x - me->x, y = cj->y - me->y, d = hypotf(x, y);
    return d < CJ_BEFORE_STAFF && (x * -sinf(a) + y * cosf(a)) > 0.6f * d;
}

static void staff_work(Place *p, Guest *g) {
    const Stop *own = &p->ways->stops[number_of(p, g)];
    int uses[8], n = 0;
    for (int u = 0; u < USE_COUNT && n < 8; u++)
        if (fits(p->ways, own, u, 1)) uses[n++] = u;
    int walks = own->kind == FLOOR && g->family >= 0 && FAMILIES[g->family].walk; /* he has no counter, so he goes on errands */
    if (!n || walks) {
        keep_busy(g);
        return;
    }
    if (g->use < 0 || game_time() >= g->until) {
        float gives[8][NEED_COUNT];
        for (int i = 0; i < n; i++) memcpy(gives[i], USES[uses[i]].gives, sizeof gives[i]);
        int i = choose_action(&g->mind, uses, (const float (*)[NEED_COUNT])gives, n);
        g->use = uses[i < 0 ? 0 : i];
        did_action(&g->mind, g->use, NULL);
        g->until = game_time() + (uint32_t)stay_seconds(&g->mind, USES[g->use].least, USES[g->use].most) * 1000;
        g->clip_ends = 0;
        g->doing = USING;
    }
    if (game_time() >= g->clip_ends) next_loop(g, BLEND);
}

static void update_staff(Place *p, Guest *g) {
    if (!p->ways || g->is_held) {
        keep_busy(g);
        return;
    }
    if (g->errand.stage != NO_ERRAND) {
        keep_busy(g);
        return;
    }
    const Point *me = body_point(g);
    switch (g->doing) {
    case SERVING: {
        Guest *guest = g->serves ? &p->guests[g->serves - 1] : NULL;
        if (!guest || !guest->handle || !body_of(guest->handle) || guest->doing != USING) {
            g->serves = 0;
            g->doing = BACK_TO_WORK;
            g->since = game_time();
            turn_to(g, g->heading);
        } else if (game_time() >= g->clip_ends) {
            int bar = p->ways->is_bar;
            const Clip *c = &SERVE_CLIPS[(bar ? 2 : 0) + rand() % 2];
            play_clip(g, c, 1, BLEND);
            g->clip_ends = game_time() + (uint32_t)c->ms;
        }
        return;
    }
    case WATCHING_CJ:
        if (!cj_at_counter(p, g)) {
            g->doing = BACK_TO_WORK;
            g->since = game_time();
            turn_to(g, g->heading);
        } else if (game_time() >= g->clip_ends) {
            turn_to(g, heading_to(me, player_position()));
            g->clip_ends = game_time() + 2500;
        }
        return;
    case BACK_TO_WORK:
        if (game_time() - g->since < TURN_MS) return;
        g->doing = STAYING;
        g->use = -1;
        play_motion(g);
        return;
    default:
        if (cj_at_counter(p, g)) {
            g->doing = WATCHING_CJ;
            turn_to(g, heading_to(me, player_position()));
            g->clip_ends = game_time() + 2500;
            log_line("%s: model %d looks at CJ at the counter.", p->name, g->model);
            return;
        }
        staff_work(p, g);
    }
}

/* ------------------------------------------------------------------------------------------------------------------------ guests */

void update_guest(Place *p, Guest *g) {
    if (g->is_staff) {
        update_staff(p, g);
        return;
    }
    Stop *s = stop_of(p, g);
    uint32_t passed = game_time() - g->since;
    switch (g->doing) {
    case STAYING: keep_busy(g); break;
    case COMING:
    case MOVING_ON:
        if (!walk_path(p, g)) break;
        turn_to(g, s->heading);
        g->doing = TURNING;
        g->since = game_time();
        break;
    case TURNING:
        if (passed < TURN_MS) break;
        if (s->seated == 1) {
            hold_before_seat(g, s);
            command(SET_CHAR_HEADING, "if", g->handle, (double)s->heading);
            play_clip(g, &s->way->in, 0, BLEND);
            g->doing = SITTING_DOWN;
            g->since = game_time();
        } else start_use(p, g, g->use, BLEND);
        break;
    case SITTING_DOWN:
        if (passed >= (uint32_t)s->way->in.ms - 100) start_use(p, g, g->use, AT_ONCE);
        break;
    case STANDING_UP:
        if (game_time() < g->clip_ends) break;
        let_stand(g);
        command(SET_CHAR_HEADING, "if", g->handle, (double)g->heading_up);
        start_walk(g, g->after);
        break;
    case USING:
        if (game_time() < g->clip_ends) break;
        if (g->in_last || (game_time() >= g->until && !USES[g->use].last.name)) {
            finish_use(p, g);
            break;
        }
        if (game_time() >= g->until) {
            play_clip(g, &USES[g->use].last, 0, BLEND);
            g->in_last = 1;
            g->clip_ends = game_time() + (uint32_t)USES[g->use].last.ms;
            break;
        }
        g->in_first = 0;
        next_loop(g, BLEND);
        maybe_talk(p, g);
        break;
    case TALKING: update_talk(p, g); break;
    case LEAVING:
        if (!walk_path(p, g)) break;
        log_line("%s: model %d is out and walks on.", p->name, g->model);
        become_passer(g->handle);
        drop_guest(p, g);
        g->handle = 0;
        g->is_out = 1;
        g->next_visit = game_time() + 5000;
        break;
    default: break;
    }
}

const char *what_he_does(const Place *p, const Guest *g) {
    static char text[120];
    const Stop *s = stop_of(p, g);
    const char *thing = s ? KIND_NAMES[s->kind] : "";
    switch (g->doing) {
    case ABSENT: return g->handle ? "is there" : "-";
    case STAYING:
        if (g->errand.stage != NO_ERRAND) return "goes a few steps and does something with his hands";
        snprintf(text, sizeof text, "stays at his place (%s)", g->now.name ? g->now.name : "stands");
        return text;
    case COMING: snprintf(text, sizeof text, "comes in from the street, to the %s", thing); return text;
    case MOVING_ON: snprintf(text, sizeof text, "walks to the %s", thing); return text;
    case TURNING: snprintf(text, sizeof text, "turns to the %s", thing); return text;
    case SITTING_DOWN: return "sits down";
    case USING:
        if (g->is_staff) {
            snprintf(text, sizeof text, "%s", g->use >= 0 ? USES[g->use].name : "works");
            return text;
        }
        snprintf(text, sizeof text, "%s (%s)", g->use >= 0 ? USES[g->use].name : "?", thing);
        return text;
    case STANDING_UP: return "gets up";
    case TALKING:
        snprintf(text, sizeof text, "%s model %d", g->speaks ? "listens to" : "talks with", g->partner ? p->guests[g->partner - 1].model : 0);
        return text;
    case LEAVING: return "walks out to the street";
    case SERVING: snprintf(text, sizeof text, "turns to model %d and serves him", g->serves ? p->guests[g->serves - 1].model : 0); return text;
    case WATCHING_CJ: return "looks at CJ at the counter";
    case BACK_TO_WORK: return "turns back to his work";
    }
    return "?";
}

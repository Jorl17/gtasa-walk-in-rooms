#include "visit.h"
#include "errand.h"
#include "settings.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define SAME_POINT 0.3f
#define LONGEST_LINE 12.0f /* metres of a line that we test */
#define SAME_FLOOR 0.6f    /* metres between the heights of two points in a room */
#define STREET_STEP 1.5f   /* the same outdoors */
#define LIFT 0.3f          /* metres that we raise or lower somebody while he sits down, at most */
#define TABLE_HEIGHT -0.29f
#define HEAD_HEIGHT 0.65f
#define HIP_HEIGHT -0.15f
#define NO_FLOOR -1e9f
#define TEST_NEAR 35.0f    /* metres from CJ to what we test. The models there are loaded. */
enum { UNKNOWN, OPEN, SHUT };

static int g_tests_left, g_tests_done;

void allow_tests(int count) { g_tests_left = count; }
int tests_done(void) { return g_tests_done; }
static int is_near(const Point *at) { return player_position() && distance(player_position(), at) < TEST_NEAR; }

float heading_to(const Point *from, const Point *to) { return atan2f(-(to->x - from->x), to->y - from->y) * 57.29578f; }

static Point ahead(const Point *at, float heading, float metres, float up) {
    float a = heading * 0.0174532925f;
    return (Point){at->x - sinf(a) * metres, at->y + cosf(a) * metres, at->z + up};
}

int add_node(Ways *w, const Point *at, int outside) {
    for (int i = 0; i < w->node_count; i++)
        if (hypotf(w->nodes[i].x - at->x, w->nodes[i].y - at->y) < SAME_POINT && fabsf(w->nodes[i].z - at->z) < 0.5f) {
            w->outside[i] |= (uint8_t)outside;
            return i;
        }
    if (w->node_count == MOST_NODES) return -1;
    w->nodes[w->node_count] = *at;
    w->outside[w->node_count] = (uint8_t)outside;
    return w->node_count++;
}

int stop_vertex(const Ways *w, int stop) { (void)w; return MOST_NODES + stop; }

static const Point *vertex_at(const Ways *w, int v) { return v < MOST_NODES ? &w->nodes[v] : &w->stops[v - MOST_NODES].stand; }
static int is_vertex(const Ways *w, int v) { return (v >= 0 && v < w->node_count) || (v >= MOST_NODES && v < MOST_NODES + w->stop_count); }

void open_link(Ways *w, int a, int b) {
    if (a < 0 || b < 0) return;
    w->links[a][b] = w->links[b][a] = OPEN;
}

void add_guest_way(Ways *w, int stop, const Point *points, int count) {
    int last = stop >= 0 ? stop_vertex(w, stop) : -1;
    for (int i = 0; i < count; i++) {
        int node = add_node(w, &points[i], i == count - 1);
        open_link(w, last, node);
        last = node;
    }
}

void add_door(Ways *w, const Point *before, const Point *inside) {
    open_link(w, add_node(w, before, 1), add_node(w, inside, 0));
}

int add_stop(Ways *w, const Point *at, float heading, const char *file, const char *motion, int held, int guest, int staff) {
    if (w->stop_count == MOST_THINGS_HERE) return -1;
    Stop *s = &w->stops[w->stop_count];
    memset(s, 0, sizeof *s);
    s->at = s->stand = *at;
    s->heading = heading;
    s->file = file && *file ? file : NULL;
    s->kind = kind_of_motion(file, motion, held);
    s->guest = guest;
    s->staff = staff;
    float hips, forward;
    if (held && seat_offset(file, motion, &hips, &forward)) {
        Point seat = ahead(at, heading, forward, 0);
        s->hips = at->z + hips;
        s->at = (Point){seat.x, seat.y, s->hips};
        s->seated = 2; /* until prepare_stops has found the floor before it */
        s->way = seat_way(motion);
    } else if (held) {
        s->seated = 2;
        s->kind = NO_THING;
    }
    return w->stop_count++;
}

const char *add_home_ways(Ways *w, const char *path, const char *name) {
    char section[16], line[512], other[40], *rest = NULL;
    int last = last_section(path, "Home");
    for (int i = 1; i <= last; i++) {
        snprintf(section, sizeof section, "Home%d", i);
        if (!read_numbered(path, section, "Name", 0, other, sizeof other) || strcmp(other, name)) continue;
        int numbers[MOST_NODES], count = 0;
        Point at;
        while (count < MOST_NODES && read_numbered(path, section, "Point", count + 1, line, sizeof line)) {
            if (sscanf(line, "%f , %f , %f", &at.x, &at.y, &at.z) != 3) return "Point";
            numbers[count++] = add_node(w, &at, 0);
        }
        read_numbered(path, section, "Links", 0, line, sizeof line);
        for (char *part = strtok_s(line, ", ", &rest); part; part = strtok_s(NULL, ", ", &rest)) {
            int a, b;
            if (sscanf(part, "%d-%d", &a, &b) == 2 && a >= 1 && b >= 1 && a <= count && b <= count) open_link(w, numbers[a - 1], numbers[b - 1]);
        }
        int street = read_number(section, "Street", 0, path) - 1;
        for (int k = 1; street >= 0 && street < count && read_numbered(path, section, "Away", k, line, sizeof line); k++)
            if (sscanf(line, "%f , %f , %f", &at.x, &at.y, &at.z) == 3) open_link(w, numbers[street], add_node(w, &at, 1));
        return NULL;
    }
    return NULL;
}

/* ------------------------------------------------------------------------------------------------------------------- the things */

/* The floor under a point, found within 2.5 m below `top`, or NO_FLOOR. */
static float floor_under(const Point *top) {
    Point low = {top->x, top->y, top->z - 2.5f};
    if (clear_way(top, &low)) return NO_FLOOR;
    float high = top->z, deep = low.z;
    for (int i = 0; i < 8; i++) {
        Point middle = {top->x, top->y, (high + deep) / 2};
        if (clear_way(top, &middle)) high = middle.z;
        else deep = middle.z;
    }
    return deep;
}

/* What somebody who looks at something looks at: glass, or a wall or board at the height of his eyes, or goods lower down. */
static Kind looked_at(const Stop *s) {
    Point head = ahead(&s->at, s->heading, 0, HEAD_HEIGHT), beyond = ahead(&s->at, s->heading, 0.9f, HEAD_HEIGHT);
    int wall = !clear_way(&head, &beyond), glass = wall && clear_view(&head, &beyond);
    return glass ? WINDOW : wall ? BOARD : DISPLAY;
}

/* The place before somebody behind a counter: the counter is between them, they see each other, a body fits there, and the 0.3 m before
 * it towards the counter are free, so that the point is not inside the counter. */
static int find_counter(const Stop *staff, Point *found) {
    for (float metres = 0.8f; metres < 2.05f; metres += 0.1f) {
        Point low = ahead(&staff->at, staff->heading, 0, TABLE_HEIGHT), there = ahead(&staff->at, staff->heading, metres, 0);
        Point low_there = {there.x, there.y, there.z + TABLE_HEIGHT}, eyes = ahead(&staff->at, staff->heading, 0, HEAD_HEIGHT), eyes_there = {there.x, there.y, there.z + HEAD_HEIGHT};
        Point toward = ahead(&staff->at, staff->heading, metres - 0.3f, TABLE_HEIGHT);
        if (clear_way(&low, &low_there) || !clear_view(&eyes, &eyes_there) || !clear_way(&low_there, &toward)) continue;
        if (!body_fits(&there)) continue;
        *found = there;
        return 1;
    }
    return 0;
}

/* Where somebody stands before he sits down, and after he got up. The floor must be there and free, and the seat no higher or lower than
 * we can lift him meanwhile. */
static void prepare_seat(Stop *s) {
    Point before = ahead(&s->at, s->heading, -s->way->behind, 0), after = ahead(&s->at, s->heading, -s->way->behind_out, 0);
    Point top = {before.x, before.y, s->hips + 0.3f};
    float floor = floor_under(&top);
    if (floor == NO_FLOOR) return;
    s->stand = (Point){before.x, before.y, floor + 1};
    s->off = (Point){after.x, after.y, s->stand.z};
    s->up = s->hips - s->way->in.hips - s->stand.z;
    if (fabsf(s->up) <= LIFT && body_fits(&s->stand) && body_fits(&s->off)) s->seated = 1;
}

int prepare_stops(Ways *w) {
    if (w->ready) return 0;
    if (w->prepared >= w->stop_count) {
        w->ready = 1;
        return 0;
    }
    Stop *s = &w->stops[w->prepared];
    if (!is_near(&s->at)) return 0;
    w->prepared++;
    if (s->seated && s->kind != NO_THING && s->way) prepare_seat(s);
    if (!s->seated && s->kind == DISPLAY) s->kind = looked_at(s);
    Point at;
    if (s->staff < 0 || s->kind != TILL || !find_counter(s, &at)) return 1;
    int counter = add_stop(w, &at, s->heading + 180, s->file, "", 0, -1, s->staff);
    if (counter >= 0) w->stops[counter].kind = w->is_bar ? BAR : COUNTER;
    return 1;
}

/* ------------------------------------------------------------------------------------------------------------------ the paths */

static int test_line(Ways *w, int a, int b, int *starved) {
    if (w->links[a][b]) return w->links[a][b] == OPEN;
    const Point *p = vertex_at(w, a), *q = vertex_at(w, b);
    int street = (a < MOST_NODES && w->outside[a]) || (b < MOST_NODES && w->outside[b]);
    float length = hypotf(p->x - q->x, p->y - q->y);
    if (length > LONGEST_LINE || fabsf(p->z - q->z) > (street ? STREET_STEP : SAME_FLOOR)) {
        w->links[a][b] = w->links[b][a] = SHUT;
        return 0;
    }
    if (!g_tests_left || !is_near(p) || !is_near(q)) {
        *starved = 1;
        return 0;
    }
    g_tests_left--;
    g_tests_done++;
    int open = street ? street_is_free(p, q) : way_is_free(p, q);
    w->links[a][b] = w->links[b][a] = open ? OPEN : SHUT;
    return open;
}

int find_path(Ways *w, int from, int to, Point *path, int most, int *end) {
    float length[MOST_VERTICES];
    int before[MOST_VERTICES], done[MOST_VERTICES] = {0}, starved = 0;
    int indoors = to >= 0 && from >= MOST_NODES;
    if (!is_vertex(w, from) || (to >= 0 && !is_vertex(w, to))) return 0;
    for (int i = 0; i < MOST_VERTICES; i++) { length[i] = 1e9f; before[i] = -1; }
    length[from] = 0;
    const Point *goal = to >= 0 ? vertex_at(w, to) : NULL;
    for (;;) {
        int next = -1;
        float best = 1e9f;
        for (int i = 0; i < MOST_VERTICES; i++) {
            if (done[i] || length[i] >= 1e9f) continue;
            float guess = length[i] + (goal ? distance(vertex_at(w, i), goal) : 0);
            if (guess < best) { best = guess; next = i; }
        }
        if (next < 0) return starved ? -1 : 0;
        if (next == to || (to < 0 && next < MOST_NODES && w->outside[next] && next != from)) {
            int count = 0;
            for (int i = next; i != from; i = before[i]) count++;
            if (count > most) return 0;
            for (int i = next, k = count; i != from; i = before[i]) path[--k] = *vertex_at(w, i);
            if (end) *end = next;
            return count;
        }
        done[next] = 1;
        /* Stops are where people stand or sit, and nobody walks through a seat or the place behind a counter. */
        if (next != from && next >= MOST_NODES) continue;
        /* The lines that we know first, then the untested ones from the most promising on, while tests are allowed. */
        for (int pass = 0; pass < 2; pass++)
            for (;;) {
                int chosen = -1;
                float chosen_guess = 1e9f, chosen_length = 0;
                for (int i = 0; i < MOST_VERTICES; i++) {
                    if (i == next || done[i] || !is_vertex(w, i) || (i >= MOST_NODES && i != to) || (indoors && i < MOST_NODES && w->outside[i])) continue;
                    if ((pass == 0) != (w->links[next][i] == OPEN) || w->links[next][i] == SHUT) continue;
                    float d = length[next] + distance(vertex_at(w, next), vertex_at(w, i));
                    if (d >= length[i]) continue;
                    float guess = d + (goal ? distance(vertex_at(w, i), goal) : 0);
                    if (guess < chosen_guess) { chosen_guess = guess; chosen = i; chosen_length = d; }
                }
                if (chosen < 0) break;
                if (test_line(w, next, chosen, &starved)) {
                    length[chosen] = chosen_length;
                    before[chosen] = next;
                } else if (!w->links[next][chosen]) break; /* no tests left */
            }
    }
}

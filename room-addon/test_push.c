/* Whether someone gets through a swinging door from both sides, with the code of the game.   test_push.exe <gta_sa.exe of 1.0 US>
 *
 * We run CPhysical::ApplyCollision for each touch, CPhysical::ApplySpeed for the door, and the force that shuts a door (from
 * CObject::ProcessControl, written again here). The opening is 0.95 m wide, with the hinge at x 0, and lies along x. Someone walks along y. */
#include "load_program.h"
#include <math.h>

typedef struct { float point[3], pad, normal[3], pad2; uint8_t rest[0xC]; } Touch;
_Static_assert(sizeof(Touch) == 0x2C, "a point of contact in the game");
#define APPLY_COLLISION ((uint8_t(__thiscall *)(void *, void *, Touch *, float *, float *))0x548680u)
#define APPLY_SPEED ((void(__thiscall *)(void *))0x547B80u)
#define TIME_STEP (*(float *)0xB7CB5Cu)
#define SPEED(e) ((float *)((e) + 0x44))
#define TURN(e) (*(float *)((e) + 0x58))
#define START(e) (*(float *)((e) + 0x158))
#define PLACE(e) (*(float **)((e) + 0x14) + 12)
#define LEAF 0.95f
#define BODY 0.35f
#define RADIANS 0.0174532925f

static uint8_t door[0x200], ped[0x800];
static float door_matrix[20], ped_matrix[20], least, most; /* the limits, as Open San Andreas gives them to ApplySpeed */

static void matrix(uint8_t *e, float *m, float x, float y) {
    memset(m, 0, 80);
    m[0] = m[5] = m[10] = 1;
    m[12] = x; m[13] = y;
    *(float **)(e + 0x14) = m;
}
static float angle(void) { return atan2f(-door_matrix[4], door_matrix[5]); }

static void start(float low, float high, float x, float y) {
    memset(door, 0, sizeof door);
    memset(ped, 0, sizeof ped);
    matrix(door, door_matrix, 0, 0);
    matrix(ped, ped_matrix, x, y);
    door[0x36] = 4; ped[0x36] = 3;
    *(uint32_t *)(door + 0x40) = 0x22; /* gravity, and "only turns", which makes it a door */
    *(uint32_t *)(ped + 0x40) = 0x12;  /* gravity, and "does not turn" */
    float *d = (float *)(door + 0x8C), *p = (float *)(ped + 0x8C);
    d[0] = d[1] = 5; d[2] = 0.98f; d[3] = 0.98f; d[4] = 0.1f; /* object.dat: ar_door */
    p[0] = 70; p[1] = 100; p[2] = 1; p[3] = 1; p[4] = 0.05f;
    least = low * RADIANS; most = high * RADIANS;
}

/* The place where the body of the person touches the leaf, and how deep it is in it. */
static float touch(Touch *t) {
    float a = angle(), c = cosf(a), s = sinf(a), *p = PLACE(ped), along = p[0] * c + p[1] * s;
    along = fminf(fmaxf(along, 0), LEAF);
    float qx = along * c, qy = along * s, dx = p[0] - qx, dy = p[1] - qy, d = sqrtf(dx * dx + dy * dy);
    memset(t, 0, sizeof *t);
    t->point[0] = qx; t->point[1] = qy;
    t->normal[0] = d > 1e-5f ? dx / d : 0; t->normal[1] = d > 1e-5f ? dy / d : 1;
    return BODY - d;
}

/* CObject::ProcessControl turns a door back to closed with this. */
static void shut(void) {
    float back = fminf(fmaxf(-angle(), -0.3f), 0.3f);
    if ((back > 0 && TURN(door) < 0.02f) || (back < 0 && TURN(door) > -0.02f)) TURN(door) += TIME_STEP * 0.002f * back;
    TURN(door) *= 0.98f;
}

/* The seconds until someone is through, or 0 when he is not through after 20 seconds. widest: how far the door opened, in degrees. */
static float walk(float low, float high, float x, int direction, float speed, float *widest) {
    start(low, high, x, -1.2f * direction);
    TIME_STEP = 1;
    *widest = 0;
    for (int frame = 1; frame <= 1000; frame++) {
        float *v = SPEED(ped), *p = PLACE(ped);
        v[0] = 0; v[1] = speed * direction; /* the legs give him this speed again in every frame */
        for (int k = 0; k < 4; k++) {
            Touch t;
            float a = 0, b = 0, deep = touch(&t);
            if (deep <= 0) break;
            APPLY_COLLISION(ped, door, &t, &a, &b);
            p[0] += t.normal[0] * deep;
            p[1] += t.normal[1] * deep;
        }
        p[0] = fminf(fmaxf(p[0] + v[0], 0.30f), LEAF - 0.30f); /* the posts of the opening */
        p[1] += v[1];
        shut();
        APPLY_SPEED(door);
        if (fabsf(angle()) > fabsf(*widest) * RADIANS) *widest = angle() / RADIANS;
        if (p[1] * direction > 1.2f) return frame / 50.0f;
    }
    return 0;
}

static void try(const char *what, float low, float high, int direction, int through) {
    static const float speeds[] = {0.03f, 0.08f, 0.14f};
    static const char *ways[] = {"walks", "runs", "sprints"};
    int all = 1;
    for (int i = 0; i < 3; i++)
        for (int k = 0; k < 3; k++) {
            float widest, x = 0.35f + 0.12f * (float)k, seconds = walk(low, high, x, direction, speeds[i], &widest);
            if (k == 1) printf("      he %s: %s after %.1f s, the door opens %.0f degrees\n", ways[i], seconds > 0 ? "through" : "not through", seconds > 0 ? seconds : 20, widest);
            all &= (seconds > 0) == through;
        }
    check(all, what);
}

int main(int argc, char **argv) {
    if (argc == 2) return run_with_room(argv[1]);
    if (argc < 2 || !load(argv[1], GAME_BASE, GAME_SIZE)) return printf("We cannot load the program of the game.\n"), 2;
    static const uint8_t no_sound[] = {0xC2, 0x28, 0}; /* return, without the ten arguments */
    memcpy((void *)0x506EB0, no_sound, sizeof no_sound); /* CAudioEngine::ReportCollision */
    /* Open San Andreas changes these two reads of the limit of the game (108 degrees) in the same way, to its own numbers. */
    static float minus_least;
    if (*(uint32_t *)0x548188 != 0x8CD7E8 || *(uint32_t *)0x5481CB != 0x8CD7E8) return printf("The code of the limits is different.\n"), 2;
    *(float **)0x548188 = &most;
    *(float **)0x5481CB = &minus_least;
    (void)least;
#define LIMITS(low, high) (minus_least = -(low) * RADIANS, low), high
    try("a door for both sides, from the south", LIMITS(-90, 90), 1, 1);
    try("a door for both sides, from the north", LIMITS(-90, 90), -1, 1);
    try("a door that opens only to the north, from the south", LIMITS(0, 90), 1, 1);
    try("a door that opens only to the north, from the north: nobody gets through", LIMITS(0, 90), -1, 0);
    try("a door that opens only to the south, from the south: nobody gets through", LIMITS(-90, 0), 1, 0);
    printf("%d failed\n", failed);
    return failed;
}

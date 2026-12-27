/* How Open San Andreas turns points of the original room into points of the street and back, with its own code, for the cellar in
 * Blueberry.   test_zone.exe <OSAScripts.asi, version of 26 December 2026>
 *
 * The parts of a [Zone] (Sub1Box and so on) are boxes in x and y of the original room. We check that the height does not count, and what
 * that means for a shop above a cellar. */
#include "load_program.h"
#include <math.h>

typedef struct { float degrees, cosine, sine, x, y, z, left, bottom, right, top; } Part; /* a turn, a move, and the box of the part */
typedef struct {
    uint8_t names[0x64];
    Part main;
    Part *first, *last, *end;
    uint8_t rest[0x100];
} Zone;
_Static_assert(offsetof(Zone, first) == 0x8C, "a zone in Open San Andreas");

/* (zone, script, places of x, y and z among the parameters, how many points, first parameter, parameters, 1 to the street or 0 back) */
#define CHANGE_POINTS ((void(__cdecl *)(const Zone *, const void *, const int8_t *, int, int, int, int))0x1001C380u)
#define PARAMETERS ((float *)0xA43C78u)

static Part part(float degrees, float ix, float iy, float iz, float x, float y, float z) {
    float a = degrees * 0.0174532925f, c = roundf(cosf(a)), s = roundf(sinf(a));
    return (Part){.degrees = degrees, .cosine = c, .sine = s, .x = x - (ix * c - iy * s), .y = y - (ix * s + iy * c), .z = z - iz};
}

static int turns(const Zone *z, int to_street, float x, float y, float height, float ex, float ey, float ez) {
    static const int8_t point[] = {1, 0, 1, 2};
    static int script;
    float *p = PARAMETERS;
    p[0] = x; p[1] = y; p[2] = height;
    CHANGE_POINTS(z, &script, point, 1, 0, 3, to_street);
    printf("      %.2f %.2f %.2f -> %.2f %.2f %.2f\n", x, y, height, p[0], p[1], p[2]);
    return fabsf(p[0] - ex) < 0.05f && fabsf(p[1] - ey) < 0.05f && fabsf(p[2] - ez) < 0.05f;
}

int main(int argc, char **argv) {
    if (argc == 2) return run_with_room(argv[1]);
    static const uint8_t start[] = {0x83, 0xEC, 0x14, 0x83, 0x7C, 0x24, 0x24, 0};
    if (argc < 2 || !load(argv[1], MOD_BASE, MOD_SIZE) || memcmp((void *)0x1001C380, start, sizeof start)) return printf("This is not the version that we know.\n"), 2;
    /* The numbers of OSAAddon.ini for AmmuBlueberry. */
    static Zone z;
    static Part parts[2];
    z.main = part(90, 295.741f, -82.661f, 1000.52f, 251.7037f, -176.9219f, 0.6112f);
    parts[0] = part(-90, 303.08f, -61.23f, 1000.52f, 250.844f, -169.222f, -4.499f);
    parts[0].left = 297; parts[0].bottom = -70; parts[0].right = 326; parts[0].top = -55;
    parts[1] = part(-90, 301.89f, -77.26f, 1000.52f, 250.844f, -167.722f, -4.499f);
    parts[1].left = 299.5f; parts[1].bottom = -79.5f; parts[1].right = 304.5f; parts[1].top = -75;
    z.first = parts; z.last = z.end = parts + 2;

    check(turns(&z, 1, 295.741f, -82.661f, 1000.52f, 251.7037f, -176.9219f, 0.6112f), "the seller of the original room stands at our counter");
    check(turns(&z, 1, 303.08f, -61.23f, 1000.52f, 250.844f, -169.222f, -4.499f), "the firing line is in the cellar");
    check(turns(&z, 1, 303.08f, -61.23f, 1020, 250.844f, -169.222f, 14.981f), "the height does not count for that");
    check(turns(&z, 0, 250.844f, -169.222f, -4.499f, 303.08f, -61.23f, 1000.52f), "a point in the cellar comes back as one of the range");
    check(turns(&z, 0, 251.7037f, -176.9219f, 0.6112f, 310.78f, -60.37f, 1005.63f), "WRONG in the game: the counter comes back as a point 5 m above the floor of the range");
    float *p = PARAMETERS;
    float back[3] = {p[0], p[1], p[2]};
    check(turns(&z, 1, back[0], back[1], back[2], 251.7037f, -176.9219f, 0.6112f), "but a script that uses this point again gets the counter");

    /* With a part for the shop first, both ways are right upstairs, and the way back from the cellar is wrong. */
    static Part other[3];
    other[0] = z.main;
    other[0].left = 285; other[0].bottom = -90; other[0].right = 299.4f; other[0].top = -75;
    other[1] = parts[0]; other[2] = parts[1];
    z.first = other; z.last = z.end = other + 3;
    check(turns(&z, 0, 251.7037f, -176.9219f, 0.6112f, 295.741f, -82.661f, 1000.52f), "with the shop first, the counter comes back right");
    check(turns(&z, 0, 252, -177, -4.499f, 295.66f, -82.96f, 995.41f), "but a point of the cellar below the counter becomes one of the shop");
    printf("%d failed\n", failed);
    return failed;
}

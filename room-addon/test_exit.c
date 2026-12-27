/* Which place CJ comes out at when he leaves the original room, with the code of the game.   test_exit.exe <gta_sa.exe of 1.0 US>
 *
 * We put the program at its usual address and call CEntryExit::TransitionStarted for the door inside the room. It selects the side where
 * someone comes out, and CEntryExit::TransitionFinished then takes the place from the bytes 0x20 to 0x2B of that side. */
#include "load_program.h"

typedef struct Door {
    char name[8];
    float left, top, right, bottom, z, angle, place[3], heading; /* top is the larger y, as in the game */
    uint16_t flags;
    uint8_t area, sky, from, to, people, pad;
    struct Door *other;
} Door;
_Static_assert(sizeof(Door) == 0x3C, "the size of an entrance in the game");

#define TRANSITION_STARTED ((uint8_t(__thiscall *)(Door *, void *))0x43FFD0u)
#define IN_AREA ((uint8_t(__thiscall *)(Door *, const float *))0x43E460u)
#define COMES_OUT_AT (*(Door **)0x96A7C0u)
#define CAN_START 0x609590u /* the last question of TransitionStarted, after it has selected the side */
#define IS_TIME 0x52CEE0u
#define ENABLED 0x4000u

int main(int argc, char **argv) {
    if (argc == 2) return run_with_room(argv[1]);
    if (argc < 2 || !load(argv[1], GAME_BASE, GAME_SIZE)) return printf("We cannot load the program of the game.\n"), 2;
    static const uint8_t yes[] = {0xB0, 1, 0xC3}, no[] = {0x30, 0xC0, 0xC3};
    static uint8_t cj[0x800];
    memcpy((void *)IS_TIME, yes, sizeof yes);
    memcpy((void *)CAN_START, no, sizeof no); /* so that it ends there */

    /* GENOTB in Montgomery and its other side, as CEntryExitManager::AddOne stores the lines of the map files. */
    static Door street = {.name = "GENOTB", .left = 1287.66f, .right = 1289.94f, .bottom = 270.5f, .top = 271.5f, .z = 19.5554f,
                          .place = {1291.9f, 269.445f, 20}, .flags = ENABLED | 4, .to = 24};
    static Door room = {.name = "GENOTB", .left = 833.819f, .right = 835.819f, .bottom = 6.418f, .top = 8.418f, .z = 1004.18f,
                        .place = {833.819f, 7.418f, 1004.18f}, .flags = ENABLED | 4, .area = 3, .to = 24};
    street.other = &room;
    room.other = &street;
    const float outside[3] = {1288.8f, 271, 19.55f}, inside[3] = {834.8f, 7.4f, 1004.18f};
    check(IN_AREA(&street, outside) && IN_AREA(&room, inside), "CJ can use both sides with the original height");

    street.z = 19.5554f - 130;
    COMES_OUT_AT = NULL;
    check(!IN_AREA(&street, outside), "with the teleport put away, he cannot use it in the street");
    check(IN_AREA(&room, inside), "but he can use the door inside the room");
    TRANSITION_STARTED(&room, cj);
    const Door *out = COMES_OUT_AT;
    check(out == &street && out->place[0] == 1291.9f && out->place[1] == 269.445f && out->place[2] == 20, "and he comes out in the street at the original height, not under the map");
    if (out) printf("      he comes out at %.3f %.3f %.3f, and the height of the teleport is %.3f\n", out->place[0], out->place[1], out->place[2], out->z);
    printf("%d failed\n", failed);
    return failed;
}

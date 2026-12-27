/* The kinds of things in a room and what people do there. Every animation is one of the game's own: tools_py/ifp.py --check things.c
 * finds each one in its .ifp file and compares its length and whether it moves the body. The game has no animation for sweeping. */

#include "things.h"
#include <string.h>

const char *const KIND_NAMES[KIND_COUNT] = {"nothing", "counter", "shelf", "table", "bar", "machine", "bench", "window", "notice board",
                                            "telephone", "bed", "workbench", "till", "wall", "floor", "goods on show"};

#define SITTING(f, n, ms) {f, n, ms, 0, -0.54f, -0.51f} /* the hips of SEAT_idle, measured from the place of the person */
#define OFFICE(n, ms) {"INT_OFFICE", n, ms, 0, -0.40f, 0}
#define FOOD(n, ms) {"FOOD", n, ms, 0, -0.72f, -0.05f}
#define STAND(f, n, ms) {f, n, ms, 0, 0, 0}
#define NONE {0}
/*                          hunger thirst rest curious company business */
#define GIVES(a, b, c, d, e, f) {a, b, c, d, e, f}

/* The ways onto a seat that the game itself uses: a chair or a bench from the front, a chair at a desk and a seat at a table from behind.
 * The numbers are the place of the body at the end of `in` and at the start of `out`, from the .ifp files (tools_py/ifp.py). The last two
 * end turned round. */
static const SeatWay SEAT_WAYS[] = {
    {{"PED", "SEAT_down", 1500, 1, -0.54f, -0.51f}, {"PED", "SEAT_up", 1167, 1, -0.54f, -0.51f}, -0.51f, -0.51f, 0},
    {{"INT_OFFICE", "OFF_Sit_In", 2767, 1, -0.40f, 0.81f}, {"INT_OFFICE", "OFF_Sit_2Idle_180", 2833, 1, -0.40f, 0.78f}, 0.81f, 0.78f, 180},
    {{"FOOD", "FF_Sit_In", 3000, 1, -0.37f, 0.95f}, {"FOOD", "FF_Sit_Out_180", 2833, 1, -0.37f, 0.95f}, 0.95f, 0.94f, 180},
};

const SeatWay *seat_way(const char *motion) {
    if (!motion) return NULL;
    if (!_strnicmp(motion, "OFF_Sit", 7)) return &SEAT_WAYS[1];
    if (!_strnicmp(motion, "FF_Sit", 6)) return &SEAT_WAYS[2];
    if (!_strnicmp(motion, "SEAT_", 5) || !_strnicmp(motion, "Seat_talk", 9)) return &SEAT_WAYS[0];
    return NULL;
}

const Use USES[] = {
    {"pays at the counter", COUNTER, 0, NONE, NONE, {STAND("INT_SHOP", "shop_pay", 6667)}, 7, 14, GIVES(0, 0, 0, 0, .1f, 1), 1},
    {"writes on a slip at the counter", COUNTER, 0, NONE, NONE, {STAND("OTB", "betslp_loop", 2667), STAND("OTB", "betslp_tnk", 5600)}, 8, 20, GIVES(0, 0, 0, .1f, 0, .6f), 0},
    {"leans on the counter and waits", COUNTER, 0, NONE, NONE, {STAND("BAR", "Barcustom_loop", 2000)}, 6, 15, GIVES(0, 0, .1f, 0, .3f, .2f), 1},
    {"takes a thing, looks at it and puts it back", SHELF, 0, STAND("CARRY", "liftup105", 667), STAND("CARRY", "putdwn105", 533),
     {STAND("INT_SHOP", "shop_lookA", 2000), STAND("INT_SHOP", "shop_lookB", 3000)}, 6, 16, GIVES(0, 0, 0, .6f, 0, .3f), 0},
    {"looks along the shelf", SHELF, 0, NONE, NONE, {STAND("INT_SHOP", "shop_shelf", 2333), STAND("INT_SHOP", "shop_loop", 2000)}, 8, 20, GIVES(0, 0, 0, .7f, 0, .1f), 0},
    {"kneels at the lowest shelf", SHELF, 0, NONE, NONE,
     {STAND("COP_AMBIENT", "Copbrowse_loop", 2333), STAND("COP_AMBIENT", "Copbrowse_nod", 4000), STAND("COP_AMBIENT", "Copbrowse_shake", 1833)}, 8, 18, GIVES(0, 0, 0, .6f, 0, .1f), 0},
    {"reads at the table", TABLE_CHAIR, 0, NONE, NONE, {OFFICE("OFF_Sit_Read", 3333), OFFICE("OFF_Sit_Idle_Loop", 2067)}, 40, 120, GIVES(0, 0, .5f, .5f, 0, 0), 0},
    {"drinks at the table", TABLE_CHAIR, 0, NONE, NONE, {OFFICE("OFF_Sit_Drink", 4167), OFFICE("OFF_Sit_Idle_Loop", 2067)}, 40, 120, GIVES(0, .8f, .4f, 0, 0, 0), 0},
    {"sits at the table and watches", TABLE_CHAIR, 0, NONE, NONE, {OFFICE("OFF_Sit_Watch", 2000), OFFICE("OFF_Sit_Bored_Loop", 2833)}, 30, 90, GIVES(0, 0, .6f, .2f, 0, 0), 0},
    {"eats", TABLE_CHAIR, 0, NONE, NONE, {FOOD("FF_Sit_Eat1", 2833), FOOD("FF_Sit_Eat2", 2667), FOOD("FF_Sit_Eat3", 2667), FOOD("FF_Sit_Look", 8000)}, 60, 180, GIVES(1, .2f, .4f, 0, 0, 0), 0},
    {"drinks at the bar", BAR, 0, NONE, NONE, {STAND("BAR", "dnk_stndM_loop", 2333), STAND("BAR", "Barcustom_loop", 2000)}, 25, 70, GIVES(0, 1, 0, 0, .3f, 0), 1},
    {"plays on the machine", MACHINE, 0, NONE, NONE, {STAND("CASINO", "Slot_Plyr", 1333), STAND("CASINO", "Slot_wait", 3667), STAND("CASINO", "Slot_bet_02", 2000)}, 20, 60, GIVES(0, 0, .1f, .6f, 0, 0), 0},
    {"plays pool", MACHINE, 0, NONE, NONE, {STAND("POOL", "POOL_Idle_Stance", 2000), STAND("POOL", "POOL_ChalkCue", 4833)}, 30, 90, GIVES(0, 0, 0, .5f, .4f, 0), 0},
    {"sits", BENCH, 0, NONE, NONE, {SITTING("PED", "SEAT_idle", 2000), SITTING("MISC", "SEAT_watch", 2333), SITTING("MISC", "SEAT_LR", 3667)}, 40, 150, GIVES(0, 0, 1, .1f, 0, 0), 0},
    {"talks on the bench", BENCH, 0, NONE, NONE, {SITTING("MISC", "Seat_talk_01", 3667), {"MISC", "Seat_talk_02", 3333, 0, -0.53f, -0.54f}}, 30, 90, GIVES(0, 0, .6f, 0, .6f, 0), 0},
    {"looks out of the window", WINDOW, 0, NONE, NONE, {STAND("COP_AMBIENT", "Coplook_loop", 2667), STAND("COP_AMBIENT", "Coplook_watch", 2000), STAND("ON_LOOKERS", "lkaround_loop", 7000)}, 8, 25, GIVES(0, 0, .1f, .6f, 0, 0), 0},
    {"reads the notice board", BOARD, 0, NONE, NONE, {STAND("COP_AMBIENT", "Coplook_think", 3333), STAND("COP_AMBIENT", "Coplook_nod", 5333), STAND("ON_LOOKERS", "lkup_loop", 5333)}, 10, 25, GIVES(0, 0, 0, .5f, 0, .3f), 0},
    {"phones", TELEPHONE, -1, STAND("PED", "phone_in", 2333), STAND("PED", "phone_out", 2000), {STAND("PED", "phone_talk", 2000)}, 15, 45, GIVES(0, 0, 0, 0, .5f, .7f), 0},
    {"works at the bench", WORKBENCH, -1, STAND("CARRY", "liftup105", 667), STAND("CARRY", "putdwn105", 533), {STAND("INT_HOUSE", "wash_up", 3000), STAND("COP_AMBIENT", "Copbrowse_loop", 2333)}, 20, 60, GIVES(0, 0, 0, .1f, 0, .6f), 0},
    {"works at the till", TILL, 1, NONE, NONE, {STAND("INT_SHOP", "shop_cashier", 6667), STAND("SHOP", "SHP_Serve_Idle", 5000)}, 15, 40, GIVES(0, 0, 0, 0, 0, .5f), 0},
    {"works behind the bar", TILL, 1, NONE, NONE, {STAND("BAR", "BARman_idle", 8333), STAND("BAR", "Barserve_loop", 2333), STAND("BAR", "Barserve_glass", 3667), STAND("BAR", "Barserve_bottle", 3000)}, 15, 40, GIVES(0, 0, 0, 0, 0, .5f), 0},
    {"waits behind the counter", TILL, 1, NONE, NONE, {STAND("BAR", "BARman_idle", 8333), STAND("SHOP", "SHP_Serve_Idle", 5000), STAND("BAR", "Barserve_loop", 2333)}, 15, 40, GIVES(0, 0, 0, 0, 0, .5f), 0},
    {"leans at the wall", WALL, 0, NONE, NONE, {STAND("SMOKING", "M_smklean_loop", 5000), STAND("MISC", "Plyrlean_loop", 2667)}, 15, 45, GIVES(0, 0, .5f, 0, .1f, 0), 0},
    {"stands and looks around", FLOOR, -1, NONE, NONE, {STAND("PED", "IDLE_stance", 1500), STAND("DEALER", "DEALER_IDLE", 6667), STAND("ON_LOOKERS", "lkaround_loop", 7000)}, 8, 20, GIVES(0, 0, .1f, .2f, 0, 0), 0},
    {"looks at the goods", DISPLAY, 0, NONE, NONE, {STAND("INT_SHOP", "shop_lookA", 2000), STAND("COP_AMBIENT", "Coplook_think", 3333), STAND("COP_AMBIENT", "Coplook_loop", 2667)}, 8, 20, GIVES(0, 0, 0, .6f, 0, .2f), 0},
};
const int USE_COUNT = (int)(sizeof USES / sizeof *USES);

/* Two people who talk face to face take turns: one talks, the other listens, then he answers. */
const Clip TALK_CLIPS[] = {STAND("PED", "IDLE_chat", 6667), STAND("GANGS", "prtial_gngtlkA", 4000), STAND("GANGS", "prtial_gngtlkB", 6167),
                           STAND("GANGS", "prtial_gngtlkD", 3000), STAND("GANGS", "prtial_gngtlkF", 5167), STAND("MISC", "Idle_Chat_02", 7233)};
const Clip LISTEN_CLIPS[] = {STAND("PED", "IDLE_stance", 1500), STAND("COP_AMBIENT", "Coplook_nod", 5333), STAND("COP_AMBIENT", "Coplook_think", 3333)};
const Clip END_TALK_CLIPS[] = {STAND("PED", "endchat_01", 2000), STAND("PED", "endchat_02", 2000), STAND("PED", "endchat_03", 2333)};
const int TALK_COUNT = (int)(sizeof TALK_CLIPS / sizeof *TALK_CLIPS), LISTEN_COUNT = (int)(sizeof LISTEN_CLIPS / sizeof *LISTEN_CLIPS),
          END_TALK_COUNT = (int)(sizeof END_TALK_CLIPS / sizeof *END_TALK_CLIPS);
/* What staff do while they serve somebody at the counter: the first two in a shop, the others at a bar. */
const Clip SERVE_CLIPS[] = {STAND("SHOP", "SHP_Serve_Loop", 4167), STAND("INT_SHOP", "shop_cashier", 6667), STAND("BAR", "Barserve_give", 2333),
                            STAND("BAR", "Barserve_glass", 3667)};
const int SERVE_COUNT = (int)(sizeof SERVE_CLIPS / sizeof *SERVE_CLIPS);
/* Women use these instead of the first ones. */
const Clip WOMEN_CLIPS[][2] = {{STAND("BAR", "dnk_stndM_loop", 2333), STAND("BAR", "dnk_stndF_loop", 2333)},
                               {STAND("SMOKING", "M_smklean_loop", 5000), STAND("SMOKING", "F_smklean_loop", 4000)}};

static int starts(const char *text, const char *start) { return !_strnicmp(text, start, strlen(start)); }

Kind kind_of_motion(const char *file, const char *motion, int seated) {
    if (!motion || !*motion) return seated ? NO_THING : FLOOR;
    if (seated) {
        if (starts(motion, "OFF_Sit") || starts(motion, "FF_Sit")) return TABLE_CHAIR;
        if (starts(motion, "SEAT_") || starts(motion, "Seat_talk")) return BENCH;
        return NO_THING; /* a sofa or the chair of a barber: we do not know how people get there */
    }
    if (is_staff_motion(motion)) return starts(motion, "wash_up") ? WORKBENCH : TILL;
    if (starts(motion, "shop_") || starts(motion, "Copbrowse")) return SHELF;
    if (starts(motion, "Coplook") || starts(motion, "lkaround") || starts(motion, "lkup")) return DISPLAY; /* prepare_stops looks closer */
    if (starts(motion, "dnk_stnd") || starts(motion, "Barcustom")) return BAR;
    if (!_stricmp(file, "CASINO") || !_stricmp(file, "POOL")) return MACHINE;
    if (starts(motion, "phone")) return TELEPHONE;
    if (strstr(motion, "smklean") || starts(motion, "Plyrlean")) return WALL;
    return FLOOR;
}

int is_staff_motion(const char *motion) {
    return motion && (starts(motion, "shop_cashier") || starts(motion, "SHP_Serve") || starts(motion, "Barserve") || starts(motion, "BARman") || starts(motion, "wash_up"));
}

int uses_of(Kind kind, int staff, int *found, int most) {
    int n = 0;
    for (int i = 0; i < USE_COUNT && n < most; i++)
        if (USES[i].kind == kind && (USES[i].staff < 0 || USES[i].staff == staff)) found[n++] = i;
    return n;
}

int seat_offset(const char *file, const char *motion, float *hips, float *ahead) {
    (void)file;
    static const struct { const char *start; float hips, ahead; } SEATS[] = {
        {"OFF_Sit", -0.40f, 0}, {"FF_Sit", -0.72f, -0.05f}, {"Seat_talk_02", -0.53f, -0.54f}, {"SEAT_", -0.54f, -0.51f}, {"Seat_talk", -0.54f, -0.51f}, {"LOU_Loop", -0.41f, 0.03f}};
    for (int i = 0; motion && i < (int)(sizeof SEATS / sizeof *SEATS); i++)
        if (starts(motion, SEATS[i].start)) {
            *hips = SEATS[i].hips;
            *ahead = SEATS[i].ahead;
            return 1;
        }
    return 0;
}
const int WOMEN_COUNT = (int)(sizeof WOMEN_CLIPS / sizeof *WOMEN_CLIPS);

const Clip *for_person(const Clip *c, int woman) {
    for (int i = 0; woman && i < WOMEN_COUNT; i++)
        if (!strcmp(WOMEN_CLIPS[i][0].name, c->name)) return &WOMEN_CLIPS[i][1];
    return c;
}

/* Some uses need the thing that the animation of the spot shows: food on the table, a pool table, a machine, a bar. */
int use_fits(int use, const char *spot_file, int bar) {
    const Use *u = &USES[use];
    const char *needs = !strcmp(u->name, "eats") ? "FOOD" : !strcmp(u->name, "plays pool") ? "POOL" : !strcmp(u->name, "plays on the machine") ? "CASINO"
                      : NULL;
    if (needs) return spot_file && !_stricmp(spot_file, needs);
    /* Many people behind the counter of a shop have the motions of a barman. They have no till before them, and no bottles. */
    int barman = spot_file && !_stricmp(spot_file, "BAR");
    if (!strcmp(u->name, "works behind the bar")) return barman && bar;
    if (!strcmp(u->name, "waits behind the counter")) return barman && !bar;
    if (!strcmp(u->name, "works at the till")) return !barman;
    return 1;
}

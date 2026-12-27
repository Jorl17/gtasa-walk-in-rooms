/* Measures room-life with many places: reading the settings, and the functions of each frame with CJ far from every place.
 *     bench_life.exe <AppRecipes.RoomLife.ini> */
#define main test_main
#include "../room-life/test_room_life.c"
#undef main
#include "../room-life/crowd.c"

void set_script_variable(const char *script, int variable, int value) { (void)script; (void)variable; (void)value; }

void light_person(uint8_t *body) { (void)body; }

static double milliseconds(void) {
    LARGE_INTEGER now, each;
    QueryPerformanceCounter(&now);
    QueryPerformanceFrequency(&each);
    return (double)now.QuadPart * 1000 / (double)each.QuadPart;
}

int main(int argc, char **argv) {
    enum { TIMES = 3000 };
    if (argc != 2) return 2;
    memset(g_body_flags, 0x80, sizeof g_body_flags);
    memset(g_thing_flags, 0x80, sizeof g_thing_flags);
    double start = milliseconds();
    read_music(argv[1]);
    read_life(argv[1]);
    read_films(argv[1]);
    read_turns(argv[1]);
    read_crowds(argv[1]);
    printf("%d things with music, %d homes, %d places with people: read in %.0f ms\n", music_count(), home_count(), g_place_count, milliseconds() - start);
    *(Point *)player_position() = (Point){-2800, 2900, 10};
    *(Point *)camera_position() = (Point){-2800, 2900, 12};
    double music = 0, life = 0, crowds = 0, rest = 0;
    for (int i = 0; i < TIMES; i++) {
        g_now += 200; /* so that life and crowds, which run 5 times in a second, run each time */
        double a = milliseconds();
        update_music(0.016f);
        double b = milliseconds();
        update_life();
        double c = milliseconds();
        update_crowds();
        double d = milliseconds();
        update_films();
        update_turns(0.016f);
        music += b - a; life += c - b; crowds += d - c; rest += milliseconds() - d;
    }
    printf("each frame: music %.1f us, films and things that turn %.1f us. Five times in a second: homes %.1f us, people %.1f us\n", music / TIMES * 1000, rest / TIMES * 1000,
           life / TIMES * 1000, crowds / TIMES * 1000);
    return 0;
}

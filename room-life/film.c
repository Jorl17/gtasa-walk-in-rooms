/* Films on a screen: a model with one texture, which we change every few seconds. The stills are in the texture archive of the model.
 * The light of the screen flickers a little, also on the people in the first rows. */

#include "film.h"
#include "game.h"
#include "settings.h"
#include <stdio.h>
#include <string.h>

#define MOST_STILLS 16
#define SEEN_FROM 45.0f    /* metres. The screen cannot be seen from further away. */
#define FLICKER_MS 80
#define LIGHT_PART 0.45f   /* how strong the light on the people is, against the colour of the still */
#define FADE_MS 350        /* each still begins a little darker */

typedef struct { char texture[32]; uint32_t ms; int colour[3]; } Still; /* colour: the light that this still throws into the hall */
typedef struct {
    char name[40];
    int model;
    Point screen, light;
    float reach;
    Still stills[MOST_STILLS];
    int count, shown;
    uint32_t length;
} Film;
static Film *g_films;
static int g_film_count;

int film_count(void) { return g_film_count; }

/* The still for this moment, and for how long it has been there. */
static int still_now(const Film *f, uint32_t now, uint32_t *since) {
    uint32_t t = now % f->length;
    for (int i = 0; i < f->count; i++) {
        if (t < f->stills[i].ms) { *since = t; return i; }
        t -= f->stills[i].ms;
    }
    return 0;
}

/* 0.86 to 1: the same value for everybody during FLICKER_MS. */
static float brightness(uint32_t now, uint32_t since) {
    uint32_t n = now / FLICKER_MS * 2654435761u;
    float value = 0.86f + 0.14f * (float)(n >> 24) / 255;
    return since < FADE_MS ? value * (0.35f + 0.65f * (float)since / FADE_MS) : value;
}

static void show(Film *f, uint32_t now) {
    uint32_t since = 0;
    int i = still_now(f, now, &since);
    const Still *s = &f->stills[i];
    float b = brightness(now, since);
    if (!set_screen(f->model, s->texture, (uint8_t)(255 * b))) return;
    if (f->shown < 0) log_line("%s: the film runs.", f->name);
    f->shown = i;
    b *= LIGHT_PART;
    command(DRAW_LIGHT_WITH_RANGE, "fffiiif", (double)f->light.x, (double)f->light.y, (double)f->light.z, (int)((float)s->colour[0] * b),
            (int)((float)s->colour[1] * b), (int)((float)s->colour[2] * b), (double)f->reach);
}

void update_films(void) {
    const Point *camera = camera_position();
    for (int i = 0; i < g_film_count; i++)
        if (distance(camera, &g_films[i].screen) < SEEN_FROM) show(&g_films[i], game_time());
}

void read_films(const char *path) {
    char section[16], key[16], line[160];
    int last = last_section(path, "Film");
    g_film_count = 0;
    g_films = new_list(last, sizeof *g_films);
    for (int i = 1; i <= last; i++) {
        Film f = {.shown = -1};
        snprintf(section, sizeof section, "Film%d", i);
        f.model = read_number(section, "Model", 0, path);
        if (!f.model) continue;
        read_setting(section, "Name", section, f.name, sizeof f.name, path);
        read_setting(section, "Screen", "", line, sizeof line, path);
        int ok = sscanf(line, "%f , %f , %f", &f.screen.x, &f.screen.y, &f.screen.z) == 3;
        read_setting(section, "Light", "", line, sizeof line, path);
        ok &= sscanf(line, "%f , %f , %f , %f", &f.light.x, &f.light.y, &f.light.z, &f.reach) == 4;
        while (f.count < MOST_STILLS) {
            Still *s = &f.stills[f.count];
            float seconds;
            snprintf(key, sizeof key, "Still%d", f.count + 1);
            if (!read_setting(section, key, "", line, sizeof line, path)) break;
            if (sscanf(line, "%31[^ ,] , %f , %d , %d , %d", s->texture, &seconds, &s->colour[0], &s->colour[1], &s->colour[2]) != 5 || seconds <= 0) { ok = 0; break; }
            s->ms = (uint32_t)(seconds * 1000);
            f.length += s->ms;
            f.count++;
        }
        if (ok && f.count) g_films[g_film_count++] = f;
        else log_line("We cannot read [%s].", section);
    }
}

/* The hours of the day in which something runs. */

#include "game.h"
#include <stdio.h>

int read_times(const char *text, Times *times) {
    float h[6];
    int n = sscanf(text, "%f , %f , %f , %f , %f , %f", &h[0], &h[1], &h[2], &h[3], &h[4], &h[5]);
    if (n < 2 || n % 2) return 0;
    for (times->count = 0; times->count < n / 2; times->count++) {
        times->from[times->count] = (int)(h[2 * times->count] * 60);
        times->to[times->count] = (int)(h[2 * times->count + 1] * 60);
    }
    return 1;
}

int in_times(const Times *times) {
    int now = game_minute();
    for (int i = 0; i < times->count; i++) {
        int from = times->from[i], to = times->to[i];
        if (from <= to ? now >= from && now < to : now >= from || now < to) return 1;
    }
    return 0;
}

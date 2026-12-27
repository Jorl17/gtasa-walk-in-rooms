#include "choice.h"
#include <stdlib.h>

static float some(float least, float most) { return least + (most - least) * (float)(rand() % 1000) / 1000; }

void new_mind(Mind *m) {
    for (int i = 0; i < NEED_COUNT; i++) {
        m->need[i] = some(0, 0.7f);
        m->speed[i] = some(0.05f, 0.5f);
    }
    m->mood = some(0, 1);
    for (int i = 0; i < REMEMBERED; i++) m->last[i] = -1;
    m->minute = -1;
}

void grow_needs(Mind *m, int minute) {
    if (m->minute >= 0) {
        int passed = (minute - m->minute + 1440) % 1440;
        for (int i = 0; i < NEED_COUNT; i++) {
            m->need[i] += m->speed[i] * (float)passed / 60;
            if (m->need[i] > 1) m->need[i] = 1;
        }
    }
    m->minute = minute;
}

int did_lately(const Mind *m, int id) {
    for (int i = 0; i < REMEMBERED; i++)
        if (m->last[i] == id) return 1;
    return 0;
}

int choose_action(const Mind *m, const int *ids, const float (*gives)[NEED_COUNT], int count) {
    float weight[64], sum = 0;
    int fresh = 0;
    if (count > 64) count = 64;
    for (int i = 0; i < count; i++) fresh += !did_lately(m, ids[i]);
    for (int i = 0; i < count; i++) {
        weight[i] = 0;
        if (fresh && did_lately(m, ids[i])) continue;
        float w = 0.08f; /* something that he does not need at all still happens now and then */
        for (int n = 0; n < NEED_COUNT; n++) w += m->need[n] * gives[i][n];
        weight[i] = w * w;
        sum += weight[i];
    }
    if (sum <= 0) return count ? rand() % count : -1;
    float pick = some(0, sum);
    for (int i = 0; i < count; i++)
        if ((pick -= weight[i]) <= 0 && weight[i] > 0) return i;
    for (int i = count - 1; i >= 0; i--)
        if (weight[i] > 0) return i;
    return -1;
}

void did_action(Mind *m, int id, const float *gives) {
    for (int i = REMEMBERED - 1; i > 0; i--) m->last[i] = m->last[i - 1];
    m->last[0] = id;
    for (int n = 0; gives && n < NEED_COUNT; n++) {
        m->need[n] -= gives[n] * 0.8f;
        if (m->need[n] < 0) m->need[n] = 0;
    }
}

int stay_seconds(const Mind *m, int least, int most) {
    float calm = 1.25f - 0.5f * m->mood; /* 0.75 to 1.25 */
    return (int)(some((float)least, (float)most) * calm);
}

int wants_to_go(const Mind *m, int actions_done) {
    float largest = 0;
    for (int n = 0; n < NEED_COUNT; n++)
        if (m->need[n] > largest) largest = m->need[n];
    /* Who still needs something stays; who has done a lot or is restless goes. */
    float go = 0.15f + 0.2f * (float)actions_done + 0.25f * m->mood - 0.4f * largest;
    return some(0, 1) < go;
}

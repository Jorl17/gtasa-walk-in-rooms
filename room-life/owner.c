#include "owner.h"
#include "person.h"

#define MOST_OWNED 160

static struct { int handle; enum Owner owner; } g_owned[MOST_OWNED];

/* A place in the list whose person no longer exists is free again. */
static int find(int handle) {
    int free = -1;
    for (int i = 0; i < MOST_OWNED; i++) {
        if (g_owned[i].handle && !body_of(g_owned[i].handle)) g_owned[i].handle = 0;
        if (g_owned[i].handle == handle && handle) return i;
        if (!g_owned[i].handle && free < 0) free = -2 - i;
    }
    return free;
}

int take_person(int handle, enum Owner owner) {
    if (!handle || !body_of(handle)) return 0;
    int i = find(handle);
    if (i >= 0) return g_owned[i].owner == owner;
    if (i == -1) return 0; /* the list is full */
    g_owned[-2 - i].handle = handle;
    g_owned[-2 - i].owner = owner;
    return 1;
}

void free_person(int handle) {
    int i = handle ? find(handle) : -1;
    if (i >= 0) g_owned[i].handle = 0;
}

enum Owner owner_of(int handle) {
    int i = handle ? find(handle) : -1;
    return i >= 0 ? g_owned[i].owner : NOBODY;
}

#ifndef OWNER_H
#define OWNER_H
#include "game.h"

/* Each person has one owner in this add-on: a home, a place, or the seat of a script. Two owners that give a person tasks at the same
 * time crashed the game. Who wants to give a person tasks takes him first, and lets him go when he is done. */

enum Owner { NOBODY, HOME_OWNS, PLACE_OWNS, SEAT_OWNS };

/* Returns 1 when he was nobody's or already belonged to `owner`. */
int take_person(int handle, enum Owner owner);
void free_person(int handle);
enum Owner owner_of(int handle); /* NOBODY also for a handle that is no longer in use */
#endif

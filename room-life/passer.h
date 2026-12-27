#ifndef PASSER_H
#define PASSER_H
#include "game.h"

/* Passers-by and guests. A guest who leaves is let go on the street, and the game treats him as a passer-by. Now and then a real passer-by
 * close to the door goes in as a guest, in the place of somebody whom we would have created: so there are never more people than before. */

void read_passers(const char *path);
int passer_now(void); /* whether the next guest who comes should be a passer-by */
/* The handle and the model of a passer-by within reach of this point on the street who has nothing else to do, or 0. */
int find_passer_by(const Point *point, int *model);
int take_passer_by(int handle, int *type); /* he becomes a guest. Returns 0 when that is not possible. */
/* One of our guests is on the street again, and the game treats him like everybody there. He does not come back in as a passer-by. */
void become_passer(int handle);
#endif

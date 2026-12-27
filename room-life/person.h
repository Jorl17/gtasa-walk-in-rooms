#ifndef PERSON_H
#define PERSON_H
#include "game.h"

/* What the people of homes (life.c) and of other places (crowd.c) have in common. */

#define DOWN 1.0f /* metres from the middle of a person to his feet */

void read_people_limit(const char *path);
int most_people(void);               /* the limit for the people of our places: those of homes, and everybody in a room whom a script or an add-on made */
int is_scripted(const uint8_t *body); /* one of those people, but not CJ */
int is_passer_by(const uint8_t *body); /* somebody whom the game made and who walks */
int people_of_places(int (*from_home)(const uint8_t *body)); /* how many there are now. Other mods put people in the street, and those do not count. */
int free_places(void);               /* how many more people we may create before too few places are left for passers-by and drivers */

/* Returns the handle, or 0 while the model is not loaded. at: the middle of the body. */
int create_person(int model, int type, const Point *at);
uint8_t *body_of(int handle); /* NULL when he does not exist any more */
/* CJ hurt him, or shoots near him: he runs away, and the game does the rest. Returns 1 then. */
int runs_away(int handle, int health, int shooting);
int health_of(int handle);
void let_go(int handle); /* the game treats him like everybody in the street */

/* The animations of ped.ifp are always there, and must never be released. */
void request_animations(const char *file); /* each request needs one release. The file stays until the last one. */
void release_animations(const char *file);
int has_animations(const char *file);
void keep_animations(void); /* in each frame: look at one of the files in use, and ask for it again when the game has thrown it out */
#endif

#ifndef LIFE_H
#define LIFE_H
#include <stdint.h>
void read_life(const char *path);
void update_life(void);
void keep_homes_on_seats(void); /* in each frame, after the game has moved everybody */
int home_count(void);
int is_from_home(const uint8_t *body);
int life_expects(void); /* how many people of the homes near CJ can still appear */
#endif

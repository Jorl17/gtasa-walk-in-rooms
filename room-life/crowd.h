#ifndef CROWD_H
#define CROWD_H
void read_crowds(const char *path);
void update_crowds(void);
void keep_guests_on_seats(void); /* in each frame, after the game has moved everybody */
int crowd_place_count(void);
#endif

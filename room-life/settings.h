#ifndef SETTINGS_H
#define SETTINGS_H
#include <windows.h>

/* Read the settings file of this add-on. The functions return the same as GetPrivateProfileString and GetPrivateProfileInt of Windows,
 * but they keep the file in memory, so that the time to read all places does not grow with the square of their number. */

DWORD read_setting(const char *section, const char *key, const char *otherwise, char *out, DWORD size, const char *path);
int read_number(const char *section, const char *key, int otherwise, const char *path);
/* Read KeyN, or Key when the number is 0. Returns the length, 0 without such a setting. */
int read_numbered(const char *path, const char *section, const char *key, int number, char *out, int size);
int has_section(const char *path, const char *section);
/* The number of the last section [KindN], counted from 1. Numbers can be missing, but not many in a row. */
int last_section(const char *path, const char *kind);
/* Memory with zeros for the things of a kind. Stops the game with a message when there is none. */
void *new_list(int count, size_t size);
#endif

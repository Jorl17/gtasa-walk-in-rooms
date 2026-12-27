#include "settings.h"
#include "../fast-settings/settings_file.h"
#include <stdio.h>

#define MOST_MISSING 16 /* numbers in a row without a section */

DWORD read_setting(const char *section, const char *key, const char *otherwise, char *out, DWORD size, const char *path) {
    DWORD length;
    return settings_text(section, key, otherwise, out, size, path, &length) ? length : GetPrivateProfileStringA(section, key, otherwise, out, size, path);
}

int read_number(const char *section, const char *key, int otherwise, const char *path) {
    UINT number;
    return (int)(settings_number(section, key, otherwise, path, &number) ? number : GetPrivateProfileIntA(section, key, otherwise, path));
}

int read_numbered(const char *path, const char *section, const char *key, int number, char *out, int size) {
    char name[24];
    if (number) snprintf(name, sizeof name, "%s%d", key, number);
    else snprintf(name, sizeof name, "%s", key);
    return (int)read_setting(section, name, "", out, (DWORD)size, path);
}

int has_section(const char *path, const char *section) {
    char line[8];
    const SettingsFile *f = settings_file(path);
    return f ? settings_find(f, section, "") != NULL : GetPrivateProfileSectionA(section, line, sizeof line, path) != 0;
}

int last_section(const char *path, const char *kind) {
    char section[24];
    int last = 0;
    for (int i = 1; i <= last + MOST_MISSING; i++) {
        snprintf(section, sizeof section, "%s%d", kind, i);
        if (has_section(path, section)) last = i;
    }
    return last;
}

void *new_list(int count, size_t size) {
    void *list = calloc((size_t)count + 1, size);
    if (!list) FatalAppExitA(0, "App Recipes Room Life: there is not enough memory for the places.");
    return list;
}

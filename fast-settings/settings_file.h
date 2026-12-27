/* Reads INI files as GetPrivateProfileString and GetPrivateProfileInt of Windows do, and keeps them in memory.
 *
 * Windows reads the whole file again for every key. The time to read all keys of a file therefore grows with the square of its size: a
 * file with the settings of 1,000 rooms would take minutes. We read a file once, and find each key with a hash table.
 *
 * We answer only plain cases, in which our answer is the same as that of Windows. For the others, settings_text and settings_number
 * return 0, and the caller asks Windows: names or files with characters above 127, UTF-16, values in quotes, defaults that end with a
 * space, buffers that are too small, and numbers with other characters than digits and a minus.
 *
 * Not for several threads at the same time. */

#ifndef SETTINGS_FILE_H
#define SETTINGS_FILE_H

#include <windows.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define SETTINGS_FILES 16
#define SETTINGS_CHECK_MS 500 /* how often we look whether a file has changed */

typedef struct { const char *section, *key, *value; int next; } Setting; /* next: with the same hash, plus 1 */
typedef struct {
    char path[MAX_PATH];
    char *text;
    Setting *settings;
    int *first; /* the first setting for each hash, plus 1 */
    uint32_t count, mask;
    FILETIME written;
    DWORD size, checked;
    int plain; /* 0: Windows must read this file */
} SettingsFile;

static inline char settings_lower(char c) { return c >= 'A' && c <= 'Z' ? (char)(c + 32) : c; }

static inline int settings_same(const char *a, const char *b) {
    while (*a && settings_lower(*a) == settings_lower(*b)) a++, b++;
    return settings_lower(*a) == settings_lower(*b);
}

static inline uint32_t settings_hash(const char *section, const char *key) {
    uint32_t h = 2166136261u;
    for (; *section; section++) h = (h ^ (uint8_t)settings_lower(*section)) * 16777619u;
    h = (h ^ '=') * 16777619u;
    for (; *key; key++) h = (h ^ (uint8_t)settings_lower(*key)) * 16777619u;
    return h ^ h >> 15;
}

static inline int settings_space(char c) { return c == ' ' || c == '\t'; }

/* Remove the spaces at both ends of the text from `from` to `to`. */
static inline char *settings_trim(char *from, char *to) {
    while (from < to && settings_space(*from)) from++;
    while (to > from && settings_space(to[-1])) to--;
    *to = 0;
    return from;
}

static inline Setting *settings_find(const SettingsFile *f, const char *section, const char *key) {
    if (!f->count) return NULL;
    for (int i = f->first[settings_hash(section, key) & f->mask]; i; i = f->settings[i - 1].next)
        if (settings_same(f->settings[i - 1].section, section) && settings_same(f->settings[i - 1].key, key)) return &f->settings[i - 1];
    return NULL;
}

/* Add a setting. When a file has the same key twice, the first one counts. An empty key marks the start of a section. */
static inline int settings_add(SettingsFile *f, const char *section, const char *key, const char *value) {
    if (settings_find(f, section, key)) return 0;
    uint32_t h = settings_hash(section, key) & f->mask;
    f->settings[f->count] = (Setting){section, key, value, f->first[h]};
    f->first[h] = (int)++f->count;
    return 1;
}

static inline void settings_parse(SettingsFile *f, uint32_t size) {
    uint32_t lines = 2, places = 16;
    for (uint32_t i = 0; i < size; i++) {
        if ((uint8_t)f->text[i] > 126 || !f->text[i]) return;
        lines += f->text[i] == '\n' || f->text[i] == '\r';
    }
    while (places < lines * 2) places *= 2;
    f->mask = places - 1;
    f->settings = malloc(lines * sizeof *f->settings);
    f->first = calloc(places, sizeof *f->first);
    if (!f->settings || !f->first) return;
    const char *section = NULL; /* NULL: before the first section, or in one whose name was there before. Windows does not look there. */
    for (char *line = f->text, *end; line < f->text + size; line = end + 1) {
        end = line + strcspn(line, "\r\n");
        char *from = settings_trim(line, end), *equals;
        if (*from == '[') {
            char *close = strchr(from, ']');
            section = settings_trim(from + 1, close ? close : from + strlen(from));
            if (!settings_add(f, section, "", "")) section = NULL;
        } else if (section && *from && *from != ';' && (equals = strchr(from, '=')) != NULL) {
            char *value = settings_trim(equals + 1, equals + 1 + strlen(equals + 1)), *key = settings_trim(from, equals);
            if (*key) settings_add(f, section, key, value);
        }
    }
    f->plain = 1;
}

static inline void settings_forget(SettingsFile *f) {
    free(f->text);
    free(f->settings);
    free(f->first);
    memset(f, 0, sizeof *f);
}

static inline int settings_load(SettingsFile *f, const char *path, const WIN32_FILE_ATTRIBUTE_DATA *now) {
    DWORD read = 0;
    HANDLE file = CreateFileA(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_EXISTING, 0, NULL);
    if (file == INVALID_HANDLE_VALUE) return 0;
    strcpy(f->path, path);
    f->size = now->nFileSizeLow;
    f->written = now->ftLastWriteTime;
    f->checked = GetTickCount();
    f->text = malloc((size_t)f->size + 1);
    if (f->text && ReadFile(file, f->text, f->size, &read, NULL) && read == f->size) {
        f->text[read] = 0;
        settings_parse(f, read);
    }
    CloseHandle(file);
    return 1;
}

/* The file at a full path, or NULL when Windows must read it. */
static inline SettingsFile *settings_file(const char *path) {
    static SettingsFile files[SETTINGS_FILES];
    SettingsFile *f = files;
    if (!path || !path[0] || path[1] != ':' || strlen(path) >= MAX_PATH) return NULL;
    while (f < files + SETTINGS_FILES && f->path[0] && !settings_same(f->path, path)) f++;
    if (f == files + SETTINGS_FILES) settings_forget(f = files);
    if (!f->path[0] || GetTickCount() - f->checked > SETTINGS_CHECK_MS) {
        WIN32_FILE_ATTRIBUTE_DATA now;
        if (!GetFileAttributesExA(path, GetFileExInfoStandard, &now) || now.nFileSizeHigh) return NULL;
        f->checked = GetTickCount();
        if (!f->path[0] || now.nFileSizeLow != f->size || CompareFileTime(&now.ftLastWriteTime, &f->written)) {
            settings_forget(f);
            if (!settings_load(f, path, &now)) return NULL;
        }
    }
    return f->plain ? f : NULL;
}

static inline int settings_plain_name(const char *name) {
    if (!name || !*name || settings_space(*name) || settings_space(name[strlen(name) - 1])) return 0;
    for (; *name; name++)
        if ((uint8_t)*name > 126 || (uint8_t)*name < 32) return 0;
    return 1;
}

/* Like GetPrivateProfileString, with the length in `length`. Returns 0 when the caller must ask Windows. */
static inline int settings_text(const char *section, const char *key, const char *otherwise, char *out, DWORD size, const char *path, DWORD *length) {
    if (!settings_plain_name(section) || !settings_plain_name(key) || !out) return 0;
    const SettingsFile *f = settings_file(path);
    if (!f) return 0;
    const Setting *s = settings_find(f, section, key);
    const char *text = s ? s->value : otherwise ? otherwise : "";
    size_t n = strlen(text);
    if (n + 1 > size || (n && settings_space(text[n - 1])) || (s && (*text == '"' || *text == '\''))) return 0;
    memcpy(out, text, n + 1);
    *length = (DWORD)n;
    return 1;
}

/* Like GetPrivateProfileInt, with the number in `number`. Returns 0 when the caller must ask Windows. */
static inline int settings_number(const char *section, const char *key, int otherwise, const char *path, UINT *number) {
    if (!settings_plain_name(section) || !settings_plain_name(key)) return 0;
    const SettingsFile *f = settings_file(path);
    if (!f) return 0;
    const Setting *s = settings_find(f, section, key);
    if (s) {
        size_t minus = *s->value == '-', digits = strspn(s->value + minus, "0123456789");
        if (!digits || digits > 9 || s->value[minus + digits]) return 0;
    }
    *number = s ? (UINT)atoi(s->value) : (UINT)otherwise;
    return 1;
}

#endif

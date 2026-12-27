/* Sounds of the game that repeat, for machines. The game keeps its sounds in banks: audio/CONFIG/BankLkup.dat has the place of each bank in
 * the files of audio/SFX, and a bank begins with a list of its sounds, which are plain samples of 16 bits. */

#include "sample.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef AUDIO_FOLDER
#define AUDIO_FOLDER "audio\\"
#endif
#define FILE_NAME_SIZE 52
#define MOST_SOUNDS 400
#define MOST_BYTES (4 * 1024 * 1024)
#define REPEAT 4     /* BASS_SAMPLE_LOOP */
#define AS_STREAM 3  /* BASS_SAMCHAN_NEW and BASS_SAMCHAN_STREAM. Effects work on such a channel. */
#define FADE_AWAY_MS 1000
enum { FREQUENCY = 1, VOLUME = 2, SIDE = 3 };

typedef struct { uint8_t file, pad[3]; uint32_t at, size; } Bank;
typedef struct { uint32_t at; int32_t repeat_from; uint16_t rate; int16_t headroom; } Sound;
typedef struct { uint16_t count, pad; Sound sounds[MOST_SOUNDS]; } BankHead;
_Static_assert(sizeof(BankHead) == 4804 && sizeof(Bank) == 12, "the list of sounds in a bank");
typedef struct {
    char riff[4]; uint32_t size; char wave[8]; uint32_t format_size; uint16_t kind, channels; uint32_t rate, bytes; uint16_t block, bits; char data[4]; uint32_t length;
} WaveHead;

#define BASS(result, name, ...) ((result(WINAPI *)(__VA_ARGS__))(void *)GetProcAddress(bass, name))

static int read_at(const char *path, uint32_t at, void *to, uint32_t size) {
    FILE *f = fopen(path, "rb");
    int ok = f && !fseek(f, (long)at, SEEK_SET) && fread(to, 1, size, f) == size;
    if (f) fclose(f);
    return ok;
}

/* Returns a WAV file in memory, or NULL. */
static uint8_t *wave_of(int bank_number, int index, uint32_t *size) {
    static BankHead head;
    Bank bank;
    char name[FILE_NAME_SIZE + 1] = "", path[MAX_PATH];
    if (!read_at(AUDIO_FOLDER "CONFIG\\BankLkup.dat", (uint32_t)bank_number * sizeof bank, &bank, sizeof bank) ||
        !read_at(AUDIO_FOLDER "CONFIG\\PakFiles.dat", bank.file * (uint32_t)FILE_NAME_SIZE, name, FILE_NAME_SIZE)) return NULL;
    snprintf(path, sizeof path, AUDIO_FOLDER "SFX\\%s", name);
    if (!read_at(path, bank.at, &head, sizeof head) || index >= head.count) return NULL;
    const Sound *s = &head.sounds[index];
    uint32_t end = index + 1 < head.count ? s[1].at : bank.size;
    if (end <= s->at || end - s->at > MOST_BYTES || !s->rate) return NULL;
    uint32_t length = (end - s->at) & ~1u;
    uint8_t *file = malloc(sizeof(WaveHead) + length);
    if (!file) return NULL;
    WaveHead wave = {.size = sizeof wave - 8 + length, .format_size = 16, .kind = 1, .channels = 1, .rate = s->rate, .bytes = s->rate * 2u, .block = 2, .bits = 16, .length = length};
    memcpy(wave.riff, "RIFF", 4);
    memcpy(wave.wave, "WAVEfmt ", 8);
    memcpy(wave.data, "data", 4);
    memcpy(file, &wave, sizeof wave);
    if (!read_at(path, bank.at + (uint32_t)sizeof head + s->at, file + sizeof wave, length)) { free(file); return NULL; }
    *size = (uint32_t)sizeof wave + length;
    return file;
}

DWORD start_sample(HMODULE bass, int bank, int index, float speed) {
    uint32_t size = 0;
    uint8_t *file = wave_of(bank, index, &size);
    if (!file) return 0;
    DWORD sample = BASS(DWORD, "BASS_SampleLoad", BOOL, const void *, uint64_t, DWORD, DWORD, DWORD)(TRUE, file, 0, size, 1, REPEAT);
    uint32_t rate = ((const WaveHead *)(const void *)file)->rate;
    free(file); /* BASS has a copy */
    DWORD channel = sample ? BASS(DWORD, "BASS_SampleGetChannel", DWORD, DWORD)(sample, AS_STREAM) : 0;
    if (channel) {
        BASS(BOOL, "BASS_ChannelSetAttribute", DWORD, DWORD, float)(channel, VOLUME, 0);
        BASS(BOOL, "BASS_ChannelSetAttribute", DWORD, DWORD, float)(channel, FREQUENCY, (float)rate * speed);
        BASS(BOOL, "BASS_ChannelPlay", DWORD, BOOL)(channel, FALSE);
    } else if (sample) BASS(BOOL, "BASS_SampleFree", DWORD)(sample);
    return channel;
}

void stop_sample(HMODULE bass, DWORD channel) {
    struct { DWORD frequency, channels, flags, type, resolution, plugin, sample; const char *file; } info;
    if (BASS(BOOL, "BASS_ChannelGetInfo", DWORD, void *)(channel, &info) && info.sample) BASS(BOOL, "BASS_SampleFree", DWORD)(info.sample);
}

void set_sample(HMODULE bass, DWORD channel, float volume, float side) {
    BOOL(WINAPI * set)(DWORD, DWORD, float) = BASS(BOOL, "BASS_ChannelSetAttribute", DWORD, DWORD, float);
    set(channel, SIDE, side);
    set(channel, VOLUME, volume);
    BASS(BOOL, "BASS_ChannelSlideAttribute", DWORD, DWORD, float, DWORD)(channel, VOLUME, 0, FADE_AWAY_MS);
}

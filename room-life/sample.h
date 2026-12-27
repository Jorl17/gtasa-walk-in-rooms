#ifndef SAMPLE_H
#define SAMPLE_H
#include <windows.h>
/* Read one sound from the sound files of the game and make a BASS channel that repeats it. bass: the module of bass.dll. speed: 1 for the
 * recorded pitch. Returns 0 when it is not possible at the moment. */
DWORD start_sample(HMODULE bass, int bank, int index, float speed);
void stop_sample(HMODULE bass, DWORD channel);
/* Call this in every frame. When no more frames come, for example in the menu or behind another window, the sound fades away. */
void set_sample(HMODULE bass, DWORD channel, float volume, float side);
#endif

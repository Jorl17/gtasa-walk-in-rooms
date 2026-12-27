/* For tests that run the code of a program for 32 bits at the addresses for which it was built. */
#ifndef LOAD_PROGRAM_H
#define LOAD_PROGRAM_H
#include <windows.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define GAME_BASE 0x400000u
#define GAME_SIZE 0x1200000u
#define MOD_BASE 0x10000000u /* where a mod like OSAScripts.asi is, unless something else is there */
#define MOD_SIZE 0x400000u

static int failed;
static void check(int ok, const char *what) {
    printf("%s  %s\n", ok ? "ok    " : "FAILED", what);
    failed += !ok;
}

/* Copy the sections of a program to their addresses. We do not run anything of it, and we do not load what it needs. */
__attribute__((unused)) static int load(const char *path, uint32_t base, uint32_t size) {
    static uint8_t header[0x1000];
    DWORD got;
    HANDLE f = CreateFileA(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    if (f == INVALID_HANDLE_VALUE || !ReadFile(f, header, sizeof header, &got, NULL)) return 0;
    const IMAGE_NT_HEADERS32 *nt = (const void *)(header + ((IMAGE_DOS_HEADER *)header)->e_lfanew);
    const IMAGE_SECTION_HEADER *s = IMAGE_FIRST_SECTION(nt);
    if (nt->OptionalHeader.ImageBase != base || nt->OptionalHeader.SizeOfImage > size) return 0;
    for (int i = 0; i < nt->FileHeader.NumberOfSections; i++) {
        SetFilePointer(f, (LONG)s[i].PointerToRawData, NULL, FILE_BEGIN);
        if (!ReadFile(f, (void *)(base + s[i].VirtualAddress), s[i].SizeOfRawData, &got, NULL)) return 0;
    }
    CloseHandle(f);
    return 1;
}

/* Windows uses these addresses for other things as soon as a program runs. So we start ourselves again, and take the addresses
 * before the second process runs. */
static int run_with_room(const char *program) {
    char self[MAX_PATH], line[2 * MAX_PATH + 16];
    STARTUPINFOA start = {.cb = sizeof start, .dwFlags = STARTF_USESTDHANDLES, .hStdOutput = GetStdHandle(STD_OUTPUT_HANDLE), .hStdError = GetStdHandle(STD_ERROR_HANDLE)};
    SetHandleInformation(start.hStdOutput, HANDLE_FLAG_INHERIT, HANDLE_FLAG_INHERIT);
    PROCESS_INFORMATION child;
    DWORD result = 2;
    GetModuleFileNameA(NULL, self, MAX_PATH);
    snprintf(line, sizeof line, "\"%s\" \"%s\" loaded", self, program);
    if (!CreateProcessA(self, line, NULL, NULL, TRUE, CREATE_SUSPENDED | CREATE_NO_WINDOW, NULL, NULL, &start, &child)) return 2;
    if (VirtualAllocEx(child.hProcess, (void *)GAME_BASE, GAME_SIZE, MEM_RESERVE | MEM_COMMIT, PAGE_EXECUTE_READWRITE) &&
        VirtualAllocEx(child.hProcess, (void *)MOD_BASE, MOD_SIZE, MEM_RESERVE | MEM_COMMIT, PAGE_EXECUTE_READWRITE)) {
        ResumeThread(child.hThread);
        if (WaitForSingleObject(child.hProcess, 20000) == WAIT_OBJECT_0) GetExitCodeProcess(child.hProcess, &result);
    } else printf("The addresses are not free.\n");
    TerminateProcess(child.hProcess, 2);
    return (int)result;
}

#endif

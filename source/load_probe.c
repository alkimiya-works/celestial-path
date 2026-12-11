/* Loads CelestialPath.asi in a non-game host: must not install hooks and must not create a log. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <string.h>
#include <stdbool.h>

typedef const char *(*InfoFn)(void);
typedef LONG (*StatusFn)(void);

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    char log_path[MAX_PATH];
    strncpy(log_path, argv[1], MAX_PATH - 1);
    log_path[MAX_PATH - 1] = 0;
    char *dot = strrchr(log_path, '.');
    if (!dot) return 2;
    strcpy(dot, ".log");
    DeleteFileA(log_path);

    HMODULE module = LoadLibraryA(argv[1]);
    if (!module) {
        printf("LoadLibrary failed: %lu\n", GetLastError());
        return 1;
    }
    InfoFn info = (InfoFn)GetProcAddress(module, "CelestialPathBuildInfo");
    StatusFn status = (StatusFn)GetProcAddress(module, "CelestialPathStatus");
    if (!info || !status) {
        printf("Missing exports\n");
        FreeLibrary(module);
        return 1;
    }
    printf("%s\n", info());
    for (unsigned i = 0; i < 200 && status() < 0; ++i) Sleep(20);
    LONG value = status();
    printf("initialization_status=%ld\n", value);
    bool log_created = GetFileAttributesA(log_path) != INVALID_FILE_ATTRIBUTES;
    printf("log_created=%d\n", log_created);
    FreeLibrary(module);
    return (value == 0 && !log_created) ? 0 : 1;
}

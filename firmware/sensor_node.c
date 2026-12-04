#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef FW_VERSION
#define FW_VERSION "dev"
#endif

static int clamp_deadzone(int raw) {
    if (raw < 8) return 0;
    if (raw > 1015) return 1023;
    return raw;
}

static void handle_read(const char *arg) {
    errno = 0;
    char *end = NULL;
    long val = strtol(arg, &end, 10);

    if (errno != 0 || end == arg || (*end != '\0' && *end != '\n' && *end != '\r') ||
        val < 0 || val > 1023) {
        printf("ERR INVALID_ADC\n");
        return;
    }

    int raw = (int)val;
    int filtered = clamp_deadzone(raw);
    int duty = filtered / 4;
    printf("OK ADC=%d PWM=%d\n", raw, duty);
}

int main(void) {
    char line[128];

    while (fgets(line, sizeof(line), stdin) != NULL) {
        line[strcspn(line, "\r\n")] = '\0';
        if (line[0] == '\0') {
            continue;
        }

        if (strcmp(line, "PING") == 0) {
            printf("PONG\n");
        } else if (strcmp(line, "VERSION") == 0) {
            printf("FW_VER %s\n", FW_VERSION);
        } else if (strncmp(line, "READ ", 5) == 0) {
            handle_read(line + 5);
        } else if (strcmp(line, "QUIT") == 0) {
            printf("BYE\n");
            fflush(stdout);
            return 0;
        } else {
            printf("ERR UNKNOWN_CMD\n");
        }
        fflush(stdout);
    }
    return 0;
}

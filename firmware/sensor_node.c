#include <stdio.h>
#include <stdlib.h>

/* Simulated embedded sensor node.
 * Input: a raw ADC reading 0..1023 via argv[1] (default 512).
 * Output: "SENSOR:<raw> PWM:<duty>" where duty = raw/4 (0..255).
 * Exit code 0 on success, 1 on invalid input.
 */
int main(int argc, char **argv) {
    int raw = 512;
    if (argc > 1) {
        char *end = NULL;
        long v = strtol(argv[1], &end, 10);
        if (end == argv[1] || *end != '\0' || v < 0 || v > 1023) {
            fprintf(stderr, "invalid adc reading: %s\n", argv[1]);
            return 1;
        }
        raw = (int)v;
    }
    int duty = raw / 4;
    printf("SENSOR:%d PWM:%d\n", raw, duty);
    return 0;
}

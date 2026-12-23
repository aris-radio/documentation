/* Sends a reading every minute and says if it arrived. Usage: ./sensor PORT aa:bb:cc:dd:ee:ff */
#include <stdio.h>
#include "arisr.h"

static void on_result(void *user, int handle, bool delivered)
{
    (void)user;
    printf("message %d: %s\n", handle, delivered ? "delivered" : "lost");
    fflush(stdout);
}

static void on_message(void *user, const arisr_message_t *m)
{
    (void)user;
    if (m->authenticated) printf("received %u bytes: %.*s\n", m->len, (int)m->len, (const char *)m->data);
}

int main(int argc, char **argv)
{
    static arisr_t radio;                      /* 2 KB: better not on the stack of a microcontroller */
    unsigned v[6];
    uint8_t to[6];
    char text[32];

    if (argc != 3 || sscanf(argv[2], "%x:%x:%x:%x:%x:%x", v, v + 1, v + 2, v + 3, v + 4, v + 5) != 6) return 2;
    for (int i = 0; i < 6; i++) to[i] = (uint8_t)v[i];
    if (arisr_open_serial(&radio, argv[1], 115200) < 0) { fprintf(stderr, "cannot open %s\n", argv[1]); return 1; }
    arisr_on_result(&radio, on_result, NULL);
    arisr_on_message(&radio, on_message, NULL);

    for (int n = 1; ; n++) {
        int len = snprintf(text, sizeof text, "reading %d", n);
        int r = arisr_send(&radio, 0, to, text, (size_t)len, ARISR_RELIABLE);
        if (r < 0) fprintf(stderr, "refused (%d)\n", r);
        if (arisr_poll(&radio, 60000) < 0) return 1;       /* one minute attending to the module */
    }
}

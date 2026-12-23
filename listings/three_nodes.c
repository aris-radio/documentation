/* Three nodes in the simulator: A and C do not hear each other. */
#include <stdio.h>
#include "arisr_sim.h"

int main(void)
{
    sim_reset(1, 7, 0, 290, 10000);                 /* seed, SF7, EU868, path loss 2.90, a HELLO every 10 s */
    int step = sim_range_m() * 7 / 10;
    int a = sim_add(0, 0, ARISR_ROLE_NODE, 0, 1, 1);
    int b = sim_add(step, 0, ARISR_ROLE_RELAY, 0, 1, 1);
    int c = sim_add(2 * step, 0, ARISR_ROLE_NODE, 0, 1, 1);

    sim_step(30000);
    printf("range %d m, next hop from A to C: node %d\n", sim_range_m(), sim_route_next(a, c));

    int from = sim_event_count();
    sim_send(a, c, (const uint8_t *)"hello", 5, ARISR_SEND_RELIABLE);
    sim_step(5000);
    for (int i = from; i < sim_event_count(); i++) {
        const sim_event_t *e = sim_event(i);
        if (e->type == SIM_EVT_TX_START) printf("%6d ms  node %d transmits %d bytes\n", e->t, e->node, e->len);
        if (e->type == SIM_EVT_MESSAGE) printf("%6d ms  node %d receives a message after %d hops\n", e->t, e->node, e->ttl);
        if (e->type == ARISR_EVT_SENT) printf("%6d ms  node %d knows that it arrived\n", e->t, e->node);
    }
    printf("chunks forwarded by B: %d\n", sim_stat(b, 2));
    return 0;
}

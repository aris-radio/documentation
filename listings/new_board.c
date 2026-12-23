/* What a new board has to give to firmware-core. Fill in each function for your microcontroller. */
#include "arisr_app.h"

/* SPI towards the radio: mode 0, up to 10 MHz */
static void    radio_select(void *ctx, int radio, bool on) { (void)ctx; (void)radio; (void)on; }          /* NSS, low when on */
static uint8_t radio_byte(void *ctx, uint8_t out) { (void)ctx; return out; }                              /* one byte out, one in */
static void    radio_reset(void *ctx, int radio, bool asserted) { (void)ctx; (void)radio; (void)asserted; }
static void    wait_ms(void *ctx, uint32_t ms) { (void)ctx; (void)ms; }
static bool    radio_dio0(void *ctx, int radio) { (void)ctx; (void)radio; return false; }                 /* level of the pin */

/* Two pages of flash that nothing else uses */
static void page_read(void *ctx, int page, uint32_t off, void *dst, uint32_t len) { (void)ctx; (void)page; (void)off; (void)dst; (void)len; }
static bool page_erase(void *ctx, int page) { (void)ctx; (void)page; return false; }
static bool page_write(void *ctx, int page, uint32_t off, const void *src, uint32_t len) { (void)ctx; (void)page; (void)off; (void)src; (void)len; return false; }

/* Clock, host, lights and identity */
static uint32_t now_ms(void *ctx) { (void)ctx; return 0; }
static size_t   host_space(void *ctx, int link) { (void)ctx; (void)link; return 0; }                      /* free bytes of the ring */
static void     host_write(void *ctx, int link, const uint8_t *d, size_t n) { (void)ctx; (void)link; (void)d; (void)n; }
static void     light(void *ctx, int led, bool on) { (void)ctx; (void)led; (void)on; }
static void     restart(void *ctx) { (void)ctx; }
static void     unique_id(void *ctx, uint8_t uid[12]) { (void)ctx; for (int i = 0; i < 12; i++) uid[i] = 0; }

static const board_t board = {
    .bus = { radio_select, radio_byte, radio_reset, wait_ms },
    .flash = { 4096, page_read, page_erase, page_write },
    .n_radios = 1, .board_id = 0,
    .millis = now_ms, .dio0 = radio_dio0, .link_space = host_space, .link_write = host_write,
    .led = light, .reboot = restart, .uid = unique_id,
};

static app_t app;

int main(void)
{
    app_init(&app, &board, NULL);
    for (;;) {
        /* for each byte that the host has sent:  app_host_byte(&app, LINK_UART, byte); */
        if (app_poll(&app)) { /* nothing to do until the next interrupt or millisecond: sleep */ }
    }
}

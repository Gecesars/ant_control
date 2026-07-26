// SPDX-License-Identifier: Apache-2.0
#include <cstdio>

#include "coupler/pinmap.hpp"
#include "coupler/protocol.hpp"
#include "coupler/relay_state.hpp"
#include "hardware/watchdog.h"
#include "pico/stdlib.h"

namespace coupler::pico_hal {
void init_relays();
void apply_relays(const RelayState& state);
void force_safe();
}  // namespace coupler::pico_hal

int main() {
    stdio_init_all();
    coupler::pico_hal::init_relays();
    coupler::pico_hal::force_safe();
    watchdog_enable(1000, true);

    // Rev A bring-up image. Measurement, UI and tune task are deliberately
    // enabled only after the board-level tests in docs/test-plan.md.
    while (true) {
        watchdog_update();
        tight_loop_contents();
        sleep_ms(10);
    }
}

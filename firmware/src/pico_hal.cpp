// SPDX-License-Identifier: Apache-2.0
#include "coupler/pinmap.hpp"
#include "coupler/relay_state.hpp"

#include <initializer_list>

#include "hardware/gpio.h"
#include "pico/stdlib.h"

namespace coupler::pico_hal {

void init_relays() {
    gpio_init(pinmap::kRelayEnableN);
    gpio_set_dir(pinmap::kRelayEnableN, GPIO_OUT);
    gpio_put(pinmap::kRelayEnableN, 1);

    for (const unsigned pin :
         {pinmap::kShiftData, pinmap::kShiftClock, pinmap::kShiftLatch}) {
        gpio_init(pin);
        gpio_set_dir(pin, GPIO_OUT);
        gpio_put(pin, 0);
    }
}

void apply_relays(const RelayState& state) {
    gpio_put(pinmap::kRelayEnableN, 1);
    const std::uint16_t word = state.driver_word();
    for (unsigned bit = 0; bit < 16; ++bit) {
        gpio_put(pinmap::kShiftData, (word >> bit) & 1u);
        gpio_put(pinmap::kShiftClock, 1);
        gpio_put(pinmap::kShiftClock, 0);
    }
    gpio_put(pinmap::kShiftLatch, 1);
    gpio_put(pinmap::kShiftLatch, 0);
    sleep_ms(1);
    gpio_put(pinmap::kRelayEnableN, 0);
    sleep_ms(12);
}

void force_safe() {
    apply_relays(kFailSafeBypass);
}

}  // namespace coupler::pico_hal

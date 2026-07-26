// SPDX-License-Identifier: Apache-2.0
#pragma once

#include <cstdint>

namespace coupler {

struct RelayState {
    std::uint8_t l_bits{0};
    std::uint8_t c_bits{0};
    bool cap_on_antenna{false};
    bool bypass{true};

    constexpr bool operator==(const RelayState& other) const noexcept {
        return l_bits == other.l_bits && c_bits == other.c_bits &&
               cap_on_antenna == other.cap_on_antenna &&
               bypass == other.bypass;
    }

    constexpr bool operator!=(const RelayState& other) const noexcept {
        return !(*this == other);
    }

    // Shift-register mapping, least significant bit shifted first:
    // Q0..Q6=L0..L6, Q7=CAP_SIDE, Q8..Q14=C0..C6,
    // Q15=NETWORK_ACTIVE. With every output low the DPDT relay is released
    // and its NC contacts provide the mechanical bypass path.
    constexpr std::uint16_t driver_word() const noexcept {
        if (bypass) {
            return 0;
        }
        return static_cast<std::uint16_t>(
            (l_bits & 0x7fu) |
            (static_cast<std::uint16_t>(cap_on_antenna) << 7) |
            (static_cast<std::uint16_t>(c_bits & 0x7fu) << 8) |
            (1u << 15));
    }
};

constexpr RelayState kFailSafeBypass{};

}  // namespace coupler

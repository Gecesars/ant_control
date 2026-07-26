// SPDX-License-Identifier: Apache-2.0
#pragma once

#include "coupler/measurement.hpp"

namespace coupler {

enum class SafetyDecision {
    kAllowTune,
    kWaitForRf,
    kAbortOverPower,
    kAbortOverTemperature,
    kAbortSupply,
    kAbortInvalidMeasurement,
};

struct SafetyLimits {
    double min_tune_power_w{0.5};
    double max_tune_power_w{12.0};
    double max_temperature_c{70.0};
    double min_supply_v{10.5};
    double max_supply_v{15.5};
};

SafetyDecision evaluate_tune_safety(
    const Measurement& measurement,
    const SafetyLimits& limits = {}) noexcept;

const char* to_string(SafetyDecision decision) noexcept;

}  // namespace coupler

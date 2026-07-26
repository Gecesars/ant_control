// SPDX-License-Identifier: Apache-2.0
#include "coupler/safety.hpp"

#include <cmath>

namespace coupler {

SafetyDecision evaluate_tune_safety(
    const Measurement& measurement,
    const SafetyLimits& limits) noexcept {
    if (!measurement.valid || !std::isfinite(measurement.forward_w) ||
        !std::isfinite(measurement.reflected_w)) {
        return SafetyDecision::kAbortInvalidMeasurement;
    }
    if (measurement.supply_v < limits.min_supply_v ||
        measurement.supply_v > limits.max_supply_v) {
        return SafetyDecision::kAbortSupply;
    }
    if (measurement.temperature_c > limits.max_temperature_c) {
        return SafetyDecision::kAbortOverTemperature;
    }
    if (measurement.forward_w > limits.max_tune_power_w) {
        return SafetyDecision::kAbortOverPower;
    }
    if (measurement.forward_w < limits.min_tune_power_w) {
        return SafetyDecision::kWaitForRf;
    }
    return SafetyDecision::kAllowTune;
}

const char* to_string(const SafetyDecision decision) noexcept {
    switch (decision) {
        case SafetyDecision::kAllowTune:
            return "allow_tune";
        case SafetyDecision::kWaitForRf:
            return "wait_for_rf";
        case SafetyDecision::kAbortOverPower:
            return "abort_over_power";
        case SafetyDecision::kAbortOverTemperature:
            return "abort_over_temperature";
        case SafetyDecision::kAbortSupply:
            return "abort_supply";
        case SafetyDecision::kAbortInvalidMeasurement:
            return "abort_invalid_measurement";
    }
    return "unknown";
}

}  // namespace coupler

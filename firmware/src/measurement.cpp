// SPDX-License-Identifier: Apache-2.0
#include "coupler/measurement.hpp"

#include <algorithm>
#include <cmath>

namespace coupler {

double Measurement::return_loss_db() const noexcept {
    if (!valid || forward_w <= 0.0) {
        return -std::numeric_limits<double>::infinity();
    }
    const double ratio = std::clamp(reflected_w / forward_w, 1e-12, 1.0);
    return -10.0 * std::log10(ratio);
}

double Measurement::swr() const noexcept {
    if (!valid || forward_w <= 0.0 || reflected_w < 0.0) {
        return std::numeric_limits<double>::infinity();
    }
    const double power_ratio = std::clamp(reflected_w / forward_w, 0.0, 0.998001);
    const double gamma = std::sqrt(power_ratio);
    return (1.0 + gamma) / (1.0 - gamma);
}

double detector_voltage_to_watts(
    const double volts,
    const DetectorCalibration& calibration) noexcept {
    if (calibration.slope_volts_per_db <= 0.0) {
        return 0.0;
    }
    const double detector_dbm =
        volts / calibration.slope_volts_per_db +
        calibration.intercept_dbm_at_zero_volts +
        calibration.offset_db;
    const double line_dbm = detector_dbm + calibration.path_loss_db;
    return std::pow(10.0, (line_dbm - 30.0) / 10.0);
}

}  // namespace coupler

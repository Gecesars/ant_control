// SPDX-License-Identifier: Apache-2.0
#pragma once

#include <limits>

namespace coupler {

struct DetectorCalibration {
    // AD8307 nominal law: 25 mV/dB and intercept close to -84 dBm.
    double slope_volts_per_db{0.025};
    double intercept_dbm_at_zero_volts{-84.0};
    double path_loss_db{46.0};
    double offset_db{0.0};
};

struct Measurement {
    double forward_w{0.0};
    double reflected_w{0.0};
    double frequency_hz{0.0};
    double supply_v{0.0};
    double temperature_c{0.0};
    bool valid{false};

    double return_loss_db() const noexcept;
    double swr() const noexcept;
};

double detector_voltage_to_watts(
    double volts,
    const DetectorCalibration& calibration) noexcept;

}  // namespace coupler

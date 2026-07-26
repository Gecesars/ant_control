// SPDX-License-Identifier: Apache-2.0
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <string>

#include "coupler/measurement.hpp"
#include "coupler/protocol.hpp"
#include "coupler/relay_state.hpp"
#include "coupler/safety.hpp"
#include "coupler/tuner.hpp"

namespace {

int failures = 0;

void check(const bool condition, const std::string& message) {
    if (!condition) {
        std::cerr << "FAIL: " << message << '\n';
        ++failures;
    }
}

void test_measurement() {
    coupler::Measurement m{100.0, 4.0, 14.2e6, 13.8, 30.0, true};
    check(std::abs(m.swr() - 1.5) < 1e-9, "SWR from power ratio");
    check(std::abs(m.return_loss_db() - 13.9794) < 0.001,
          "return loss");

    coupler::DetectorCalibration cal{};
    const double watts = coupler::detector_voltage_to_watts(1.7, cal);
    check(watts > 0.0 && std::isfinite(watts), "detector conversion");
}

void test_safety() {
    coupler::Measurement ok{5.0, 0.2, 7.1e6, 13.8, 35.0, true};
    check(coupler::evaluate_tune_safety(ok) ==
              coupler::SafetyDecision::kAllowTune,
          "safe tune accepted");
    ok.forward_w = 13.0;
    check(coupler::evaluate_tune_safety(ok) ==
              coupler::SafetyDecision::kAbortOverPower,
          "over-power rejected");
    ok.forward_w = 0.1;
    check(coupler::evaluate_tune_safety(ok) ==
              coupler::SafetyDecision::kWaitForRf,
          "low power waits");
}

void test_relay_mapping() {
    const coupler::RelayState state{0x55, 0x2a, true, false};
    const std::uint16_t expected =
        0x55u | (1u << 7) | (0x2au << 8) | (1u << 15);
    check(state.driver_word() == expected, "relay shift mapping");
    check(coupler::kFailSafeBypass.driver_word() == 0,
          "fail-safe bypass word");
}

void test_tuner() {
    coupler::TuneConfig config{};
    config.target_swr = 1.08;
    coupler::TuneEngine tuner(config);
    coupler::RelayState candidate = tuner.begin();

    while (tuner.status() == coupler::TuneStatus::kSearching) {
        const double dl =
            (static_cast<int>(candidate.l_bits) - 74) / 36.0;
        const double dc =
            (static_cast<int>(candidate.c_bits) - 42) / 28.0;
        const double side_penalty = candidate.cap_on_antenna ? 0.0 : 1.5;
        const double synthetic_swr =
            1.02 + dl * dl + dc * dc + side_penalty;
        candidate = tuner.observe(synthetic_swr);
    }

    const auto result = tuner.result();
    check(result.status == coupler::TuneStatus::kMatched,
          "tuner reaches synthetic match");
    check(std::abs(static_cast<int>(result.state.l_bits) - 74) <= 4,
          "tuner L near optimum");
    check(std::abs(static_cast<int>(result.state.c_bits) - 42) <= 4,
          "tuner C near optimum");
    check(result.state.cap_on_antenna, "tuner finds capacitor side");
    check(result.evaluations <= config.max_evaluations,
          "evaluation limit honored");
}

void test_protocol() {
    check(coupler::parse_command("status?\r\n").type ==
              coupler::CommandType::kStatus,
          "status command");
    check(coupler::parse_command("unsafe").type ==
              coupler::CommandType::kInvalid,
          "unknown command rejected");
    coupler::Measurement m{5.0, 0.2, 7.1e6, 13.8, 32.0, true};
    const std::string json = coupler::make_status_json(
        m, coupler::kFailSafeBypass, coupler::TuneStatus::kIdle);
    check(json.find("\"protocol\":1") != std::string::npos,
          "protocol version emitted");
    check(json.find("\"bypass\":true") != std::string::npos,
          "bypass status emitted");
}

}  // namespace

int main() {
    test_measurement();
    test_safety();
    test_relay_mapping();
    test_tuner();
    test_protocol();
    if (failures != 0) {
        std::cerr << failures << " test(s) failed\n";
        return EXIT_FAILURE;
    }
    std::cout << "all coupler core tests passed\n";
    return EXIT_SUCCESS;
}

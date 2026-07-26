// SPDX-License-Identifier: Apache-2.0
#pragma once

namespace coupler::pinmap {

constexpr unsigned kShiftData = 2;
constexpr unsigned kShiftClock = 3;
constexpr unsigned kShiftLatch = 4;
constexpr unsigned kRelayEnableN = 5;
constexpr unsigned kFrequencyInput = 6;
constexpr unsigned kI2cSda = 8;
constexpr unsigned kI2cScl = 9;
constexpr unsigned kEncoderA = 10;
constexpr unsigned kEncoderB = 11;
constexpr unsigned kEncoderSwitch = 12;
constexpr unsigned kTuneButton = 13;
constexpr unsigned kBypassButton = 14;
constexpr unsigned kPttInput = 15;
constexpr unsigned kPttOutput = 16;
constexpr unsigned kInhibitOutput = 17;
constexpr unsigned kFaultLed = 18;
constexpr unsigned kTuneLed = 19;
constexpr unsigned kPowerLed = 20;
constexpr unsigned kRfLed = 21;

}  // namespace coupler::pinmap

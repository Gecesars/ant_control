// SPDX-License-Identifier: Apache-2.0
#pragma once

#include <cstddef>
#include <string>

#include "coupler/measurement.hpp"
#include "coupler/relay_state.hpp"
#include "coupler/tuner.hpp"

namespace coupler {

enum class CommandType {
    kInvalid,
    kStatus,
    kTune,
    kBypass,
    kAbort,
    kHelp,
};

struct Command {
    CommandType type{CommandType::kInvalid};
};

Command parse_command(const std::string& line) noexcept;

std::string make_status_json(
    const Measurement& measurement,
    const RelayState& relays,
    TuneStatus tune_status);

const char* protocol_help() noexcept;

}  // namespace coupler

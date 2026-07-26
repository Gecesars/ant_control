// SPDX-License-Identifier: Apache-2.0
#include "coupler/protocol.hpp"

#include <algorithm>
#include <cctype>
#include <iomanip>
#include <sstream>

namespace coupler {

Command parse_command(const std::string& line) noexcept {
    std::string normalized = line;
    while (!normalized.empty() &&
           std::isspace(static_cast<unsigned char>(normalized.back()))) {
        normalized.pop_back();
    }
    std::transform(normalized.begin(), normalized.end(), normalized.begin(),
                   [](const unsigned char c) {
                       return static_cast<char>(std::toupper(c));
                   });

    if (normalized == "STATUS?") {
        return {CommandType::kStatus};
    }
    if (normalized == "TUNE") {
        return {CommandType::kTune};
    }
    if (normalized == "BYPASS") {
        return {CommandType::kBypass};
    }
    if (normalized == "ABORT") {
        return {CommandType::kAbort};
    }
    if (normalized == "HELP") {
        return {CommandType::kHelp};
    }
    return {CommandType::kInvalid};
}

std::string make_status_json(
    const Measurement& measurement,
    const RelayState& relays,
    const TuneStatus tune_status) {
    std::ostringstream output;
    output << std::fixed << std::setprecision(3)
           << "{\"protocol\":1"
           << ",\"tune\":\"" << to_string(tune_status) << '"'
           << ",\"valid\":" << (measurement.valid ? "true" : "false")
           << ",\"forward_w\":" << measurement.forward_w
           << ",\"reflected_w\":" << measurement.reflected_w
           << ",\"swr\":" << measurement.swr()
           << ",\"frequency_hz\":" << measurement.frequency_hz
           << ",\"supply_v\":" << measurement.supply_v
           << ",\"temperature_c\":" << measurement.temperature_c
           << ",\"l\":" << static_cast<unsigned>(relays.l_bits)
           << ",\"c\":" << static_cast<unsigned>(relays.c_bits)
           << ",\"cap_side\":\""
           << (relays.cap_on_antenna ? "antenna" : "radio") << '"'
           << ",\"bypass\":" << (relays.bypass ? "true" : "false")
           << "}\n";
    return output.str();
}

const char* protocol_help() noexcept {
    return "STATUS? | TUNE | BYPASS | ABORT | HELP\n";
}

}  // namespace coupler

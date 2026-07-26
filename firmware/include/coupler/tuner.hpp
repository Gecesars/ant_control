// SPDX-License-Identifier: Apache-2.0
#pragma once

#include <array>
#include <cstddef>
#include <cstdint>

#include "coupler/relay_state.hpp"

namespace coupler {

enum class TuneStatus {
    kIdle,
    kSearching,
    kMatched,
    kExhausted,
    kAborted,
};

struct TuneConfig {
    double target_swr{1.5};
    double minimum_improvement{0.02};
    std::size_t max_evaluations{320};
};

struct TuneResult {
    TuneStatus status{TuneStatus::kIdle};
    RelayState state{kFailSafeBypass};
    double swr{999.0};
    std::size_t evaluations{0};
};

class TuneEngine {
public:
    explicit TuneEngine(TuneConfig config = {});

    RelayState begin(const RelayState* recalled = nullptr);
    RelayState observe(double swr);
    void abort() noexcept;

    TuneResult result() const noexcept;
    TuneStatus status() const noexcept { return status_; }
    RelayState current() const noexcept { return current_; }

private:
    enum class Phase {
        kIdle,
        kRecall,
        kCoarse,
        kRefine,
        kDone,
    };

    static constexpr std::size_t kQueueCapacity = 384;

    bool enqueue(RelayState state) noexcept;
    RelayState pop_next() noexcept;
    void build_coarse_queue() noexcept;
    void build_refine_queue(std::uint8_t step) noexcept;
    void advance_phase() noexcept;
    void clear_queue() noexcept;

    TuneConfig config_;
    TuneStatus status_{TuneStatus::kIdle};
    Phase phase_{Phase::kIdle};
    RelayState current_{kFailSafeBypass};
    RelayState best_{kFailSafeBypass};
    double best_swr_{999.0};
    std::size_t evaluations_{0};
    std::uint8_t refine_step_{8};
    bool refine_improved_{false};
    std::array<RelayState, kQueueCapacity> queue_{};
    std::size_t queue_read_{0};
    std::size_t queue_write_{0};
};

const char* to_string(TuneStatus status) noexcept;

}  // namespace coupler

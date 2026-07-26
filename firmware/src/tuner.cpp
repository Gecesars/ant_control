// SPDX-License-Identifier: Apache-2.0
#include "coupler/tuner.hpp"

#include <algorithm>
#include <cmath>

namespace coupler {

namespace {

std::uint8_t clamped_add(const std::uint8_t value, const int delta) noexcept {
    return static_cast<std::uint8_t>(
        std::clamp(static_cast<int>(value) + delta, 0, 127));
}

bool valid_swr(const double swr) noexcept {
    return std::isfinite(swr) && swr >= 1.0;
}

}  // namespace

TuneEngine::TuneEngine(const TuneConfig config) : config_(config) {}

RelayState TuneEngine::begin(const RelayState* recalled) {
    clear_queue();
    evaluations_ = 0;
    best_swr_ = 999.0;
    best_ = kFailSafeBypass;
    status_ = TuneStatus::kSearching;
    refine_step_ = 8;
    refine_improved_ = false;

    if (recalled != nullptr && !recalled->bypass) {
        phase_ = Phase::kRecall;
        enqueue(*recalled);
    } else {
        phase_ = Phase::kCoarse;
        build_coarse_queue();
    }
    current_ = pop_next();
    return current_;
}

RelayState TuneEngine::observe(const double swr) {
    if (status_ != TuneStatus::kSearching) {
        return current_;
    }

    ++evaluations_;
    if (valid_swr(swr) && swr + config_.minimum_improvement < best_swr_) {
        best_swr_ = swr;
        best_ = current_;
        if (phase_ == Phase::kRefine) {
            refine_improved_ = true;
        }
    }

    if (best_swr_ <= config_.target_swr) {
        status_ = TuneStatus::kMatched;
        phase_ = Phase::kDone;
        current_ = best_;
        return current_;
    }

    if (evaluations_ >= config_.max_evaluations) {
        status_ = TuneStatus::kExhausted;
        phase_ = Phase::kDone;
        current_ = kFailSafeBypass;
        return current_;
    }

    if (queue_read_ >= queue_write_) {
        advance_phase();
    }

    if (status_ == TuneStatus::kSearching && queue_read_ < queue_write_) {
        current_ = pop_next();
    }
    return current_;
}

void TuneEngine::abort() noexcept {
    clear_queue();
    status_ = TuneStatus::kAborted;
    phase_ = Phase::kDone;
    current_ = kFailSafeBypass;
}

TuneResult TuneEngine::result() const noexcept {
    return TuneResult{status_, status_ == TuneStatus::kMatched ? best_ : current_,
                      best_swr_, evaluations_};
}

bool TuneEngine::enqueue(RelayState state) noexcept {
    state.bypass = false;
    for (std::size_t i = queue_read_; i < queue_write_; ++i) {
        if (queue_[i] == state) {
            return true;
        }
    }
    if (state == current_ || queue_write_ >= queue_.size()) {
        return false;
    }
    queue_[queue_write_++] = state;
    return true;
}

RelayState TuneEngine::pop_next() noexcept {
    if (queue_read_ >= queue_write_) {
        return kFailSafeBypass;
    }
    return queue_[queue_read_++];
}

void TuneEngine::build_coarse_queue() noexcept {
    clear_queue();
    constexpr std::array<std::uint8_t, 9> kCoarse{
        0, 16, 32, 48, 64, 80, 96, 112, 127};
    for (const bool antenna_side : {false, true}) {
        for (const std::uint8_t l : kCoarse) {
            for (const std::uint8_t c : kCoarse) {
                enqueue(RelayState{l, c, antenna_side, false});
            }
        }
    }
}

void TuneEngine::build_refine_queue(const std::uint8_t step) noexcept {
    clear_queue();
    const int s = static_cast<int>(step);
    for (const bool antenna_side : {best_.cap_on_antenna,
                                    !best_.cap_on_antenna}) {
        for (const int dl : {-s, 0, s}) {
            for (const int dc : {-s, 0, s}) {
                if (dl == 0 && dc == 0 &&
                    antenna_side == best_.cap_on_antenna) {
                    continue;
                }
                enqueue(RelayState{
                    clamped_add(best_.l_bits, dl),
                    clamped_add(best_.c_bits, dc),
                    antenna_side,
                    false});
            }
        }
    }
}

void TuneEngine::advance_phase() noexcept {
    if (phase_ == Phase::kRecall) {
        phase_ = Phase::kCoarse;
        build_coarse_queue();
        return;
    }
    if (phase_ == Phase::kCoarse) {
        phase_ = Phase::kRefine;
        refine_step_ = 8;
        refine_improved_ = false;
        build_refine_queue(refine_step_);
        return;
    }
    if (phase_ == Phase::kRefine) {
        if (refine_improved_) {
            refine_improved_ = false;
            build_refine_queue(refine_step_);
            return;
        }
        if (refine_step_ > 1) {
            refine_step_ = static_cast<std::uint8_t>(refine_step_ / 2);
            refine_improved_ = false;
            build_refine_queue(refine_step_);
            return;
        }
        status_ = TuneStatus::kExhausted;
        phase_ = Phase::kDone;
        current_ = kFailSafeBypass;
        clear_queue();
    }
}

void TuneEngine::clear_queue() noexcept {
    queue_read_ = 0;
    queue_write_ = 0;
}

const char* to_string(const TuneStatus status) noexcept {
    switch (status) {
        case TuneStatus::kIdle:
            return "idle";
        case TuneStatus::kSearching:
            return "searching";
        case TuneStatus::kMatched:
            return "matched";
        case TuneStatus::kExhausted:
            return "exhausted";
        case TuneStatus::kAborted:
            return "aborted";
    }
    return "unknown";
}

}  // namespace coupler

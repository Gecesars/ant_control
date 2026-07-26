# SPDX-License-Identifier: Apache-2.0
"""Fail-safe MicroPython bring-up image for the Pyboard v1.1 variant."""

from pyb import Accel, Pin, WDT, delay

import pinmap


class RelayDriver:
    """Bit-bang the two cascaded 74HC595 devices, LSB first."""

    def __init__(self):
        # R21 on the RF board holds OE_N high while the MCU pin is high-Z.
        self.enable_n = Pin(
            pinmap.RELAY_ENABLE_N, Pin.OUT_PP, value=1
        )
        self.data = Pin(pinmap.RELAY_DATA, Pin.OUT_PP, value=0)
        self.clock = Pin(pinmap.RELAY_CLOCK, Pin.OUT_PP, value=0)
        self.latch = Pin(pinmap.RELAY_LATCH, Pin.OUT_PP, value=0)
        self.force_bypass()

    def _shift(self, word):
        for bit in range(16):
            self.data.value((word >> bit) & 1)
            self.clock.high()
            self.clock.low()
        self.latch.high()
        self.latch.low()

    def force_bypass(self):
        """Release every relay; K0 NC contacts form the passive bypass."""
        self.enable_n.high()
        self._shift(0)
        delay(1)
        self.enable_n.low()

    def write_for_test(self, word, test_permit=False):
        """Apply a test word only when a bench procedure explicitly permits it."""
        if not 0 <= word <= 0xFFFF:
            raise ValueError("relay word must be a 16-bit unsigned value")
        if word and not test_permit:
            raise RuntimeError("non-zero relay word requires test_permit=True")
        self.enable_n.high()
        self._shift(word)
        delay(1)
        self.enable_n.low()
        delay(12)


def read_accelerometer_raw(sensor):
    """Return raw MMA7660 X/Y/Z samples; these are not calibrated g values."""
    return (sensor.x(), sensor.y(), sensor.z())


def main():
    relays = RelayDriver()
    watchdog = WDT(timeout=1000)
    accelerometer = Accel()

    # Rev A Pyboard bring-up deliberately performs no autonomous tuning.
    while True:
        watchdog.feed()
        read_accelerometer_raw(accelerometer)
        delay(100)


main()

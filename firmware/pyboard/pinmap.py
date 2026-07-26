# SPDX-License-Identifier: Apache-2.0
"""Pin assignment for the antenna-coupler Pyboard v1.1 carrier."""

RELAY_LATCH = "X5"       # PA4
RELAY_CLOCK = "X6"       # PA5 / SPI1_SCK
RELAY_ENABLE_N = "X7"    # PA6, active low
RELAY_DATA = "X8"        # PA7 / SPI1_MOSI
FREQUENCY_INPUT = "X1"   # PA0 / TIM2_CH1

ENCODER_A = "Y1"         # PC6
ENCODER_B = "Y2"         # PC7
ENCODER_SWITCH = "Y3"    # PB8
TUNE_BUTTON = "Y4"       # PB9
BYPASS_BUTTON = "Y5"     # PB12
PTT_INPUT = "Y6"         # PB13
PTT_OUTPUT = "Y7"        # PB14
INHIBIT_OUTPUT = "Y8"    # PB15

I2C_SCL = "Y9"           # PB10 / I2C2_SCL
I2C_SDA = "Y10"          # PB11 / I2C2_SDA
POWER_LED = "Y11"        # PB0
RF_LED = "Y12"           # PB1
FAULT_LED = "X11"        # PC4
TUNE_LED = "X12"         # PC5

# X9/PB6 and X10/PB7 belong to I2C1 used by the onboard MMA7660.
RESERVED_ACCEL_I2C = ("X9", "X10")

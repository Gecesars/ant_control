cmake_minimum_required(VERSION 3.20)

option(COUPLER_BUILD_PICO "Build the RP2040 firmware" OFF)
option(COUPLER_BUILD_TESTS "Build host-side tests" ON)

if(COUPLER_BUILD_PICO)
    if(NOT DEFINED ENV{PICO_SDK_PATH})
        message(FATAL_ERROR "PICO_SDK_PATH is required for COUPLER_BUILD_PICO=ON")
    endif()
    include("$ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake")
endif()

project(antenna_coupler_firmware VERSION 0.1.0 LANGUAGES C CXX ASM)

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_library(coupler_core
    src/measurement.cpp
    src/protocol.cpp
    src/safety.cpp
    src/tuner.cpp
)
target_include_directories(coupler_core PUBLIC include)
target_compile_options(coupler_core PRIVATE -Wall -Wextra -Wpedantic)

if(COUPLER_BUILD_TESTS AND NOT CMAKE_CROSSCOMPILING)
    enable_testing()
    add_executable(coupler_tests tests/test_main.cpp)
    target_link_libraries(coupler_tests PRIVATE coupler_core)
    target_compile_options(coupler_tests PRIVATE -Wall -Wextra -Wpedantic)
    add_test(NAME coupler_core COMMAND coupler_tests)
endif()

if(COUPLER_BUILD_PICO)
    pico_sdk_init()
    add_executable(antenna_coupler
        src/main_pico.cpp
        src/pico_hal.cpp
    )
    target_link_libraries(antenna_coupler
        PRIVATE
            coupler_core
            pico_stdlib
            hardware_adc
            hardware_i2c
            hardware_pio
            hardware_spi
            hardware_watchdog
    )
    target_include_directories(antenna_coupler PRIVATE include)
    pico_enable_stdio_usb(antenna_coupler 1)
    pico_enable_stdio_uart(antenna_coupler 0)
    pico_add_extra_outputs(antenna_coupler)
endif()

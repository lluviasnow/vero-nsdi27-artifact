cmake_minimum_required(VERSION 3.4.1)

FILE(GLOB_RECURSE SRC_FILES RELATIVE ${CMAKE_CURRENT_SOURCE_DIR} ${CMAKE_CURRENT_SOURCE_DIR}/lib/*.c)

message("SRC FILES: ${SRC_FILES}")

include_directories("lib/common")
include_directories("lib")

set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -Wall -Werror")

message("ARCH: ${CMAKE_ANDROID_ARCH_ABI}")

if ("${CMAKE_ANDROID_ARCH_ABI}" STREQUAL "x86_64")
    set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -DZSTD_DISABLE_ASM")
endif()

message("C_FLAGS: ${CMAKE_C_FLAGS}")

add_library(
        zstd

        SHARED

        ${SRC_FILES}
)


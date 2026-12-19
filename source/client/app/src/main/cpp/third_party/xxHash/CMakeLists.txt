cmake_minimum_required(VERSION 3.4.1)

include_directories("./")

set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -Wall -O3")

add_library(
        xxhash

        SHARED

        xxhash.c
)


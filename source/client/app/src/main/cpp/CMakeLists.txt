cmake_minimum_required(VERSION 3.22.1)
# Keep source locations useful in assertions without embedding the build host's paths.
add_compile_options("-ffile-prefix-map=${CMAKE_CURRENT_SOURCE_DIR}=/src/vero/client"
                    "-fdebug-prefix-map=${CMAKE_CURRENT_BINARY_DIR}=/build/vero/client")
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -O3")
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -O3")
include_directories(common)
add_subdirectory(third_party/Psimd)
add_subdirectory(third_party/fpzip)
set(PSIMD_SOURCE_DIR third_party/Psimd)
add_subdirectory(third_party/FP16)
add_subdirectory(third_party/zstd)
add_subdirectory(third_party/xxHash)
add_subdirectory(glclient)

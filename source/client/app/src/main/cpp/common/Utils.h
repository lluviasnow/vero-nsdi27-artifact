//
// Created by Wei Liu on 2022/11/25.
//

#ifndef IN_APP_TEST_UTILS_H
#define IN_APP_TEST_UTILS_H

#include <EGL/egl.h>

#include <unordered_map>

#include "EglFuncID.h"
#include "GLFuncID.h"

#define GET_DEVICE_ID(id) ((id) >> 32)
#define GET_FUN_ID(id) ((id)&0xFFFFFF)
#define FUN_NEED_SYNC(id) (((id) >> 24) & 0x1)
#define FUN_HAS_HOST_SYNC(id) (((id) >> 24) & 0x2)
#define likely(x) __builtin_expect(!!(x), 1)
#define unlikely(x) __builtin_expect(!!(x), 0)

#define SPIN_LOCK(lock) while ((lock).test_and_set())

#define SPIN_UNLOCK(lock) (lock).clear()

#define FAILURE_RETRY(exp)   \
    ({                       \
        __typeof__(exp) _rc; \
        do {                 \
            _rc = (exp);     \
        } while (_rc == -1); \
        _rc;                 \
    })

#define FAILURE_RETRY_SLEEP(exp) \
    ({                           \
        __typeof__(exp) _rc;     \
        do {                     \
            _rc = (exp);         \
            usleep(1000);        \
        } while (_rc == -1);     \
        _rc;                     \
    })

#define ELAPSED_MICROSECONDS(_a, _b) \
    ((_b.tv_sec - _a.tv_sec) * 1000000 + (_b.tv_nsec - _a.tv_nsec) / 1000)

#define ELAPSED_MICROSECONDS_TIME(_a, _b) \
    ((_b.tv_sec - _a.tv_sec) * 1000000 + (_b.tv_usec - _a.tv_usec))

#define ALIGN_SZ (sizeof(uint32_t))
#define ALIGN(x) (((x) + ALIGN_SZ - 1) & ~(ALIGN_SZ - 1))

using ClientStatusCallback = std::function<void(int)>;

inline int64_t get_real_time() {
    struct timeval t {};
    gettimeofday(&t, nullptr);
    return ((int64_t)t.tv_sec * 1000000 + t.tv_usec);
}

template <typename T, typename V>
inline void unordered_map_erase_with_callback(std::unordered_map<T, V>& mp,
                                              T& key,
                                              std::function<void(V)> callback) {
    if (mp.find(key) != mp.end()) {
        V value = mp[key];
        if (callback != nullptr) {
            callback(value);
        }
        mp.erase(key);
    }
}

template <typename T, typename V>
inline void unordered_map_clear_with_callback(std::unordered_map<T, V>& mp,
                                              std::function<void(V)> callback) {
    for (auto it : mp) {
        if (callback != nullptr) {
            callback(it.second);
        }
    }
    mp.clear();
}

inline size_t get_attrib_list_len(const EGLint* attrib_list) {
    size_t i = 0;
    while (attrib_list[i] != EGL_NONE) {
        i++;
    }
    return (i + 1) * sizeof(EGLint);
}

inline void sleep_for(int ms) {
    timespec t{};
    t.tv_sec = ms / 1000;
    t.tv_nsec = (ms % 1000) * 1000000;
    nanosleep(&t, nullptr);
}

inline std::string& get_function_name(int id) {
    if (id < FUNID_EGL_END) {
        return egl_id_name_map[id - 1];
    } else {
        return gl_id_name_map[id - FUNID_EGL_END];
    }
}

#endif  // IN_APP_TEST_UTILS_H

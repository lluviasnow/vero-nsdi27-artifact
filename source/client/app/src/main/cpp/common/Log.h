#pragma once
/*
 * This file contains macros that makes the android log system easier to use.
 **/

#include <android/log.h>
#include <strings.h>
#include <time.h>

#include <cstdio>

#if defined(ANDROID_SYSTEM)
#include <cutils/trace.h>
#include <stdint.h>
#endif

#define LOG_LEVEL_INFO 1
#define LOG_LEVEL_DEBUG 2
#define LOG_LEVEL_ERROR 3
#ifndef LOG_LEVEL
#define LOG_LEVEL LOG_LEVEL_ERROR
#endif
#define OPEN_OPENGL_TRACE

#define ALOGI(...) __android_log_print(ANDROID_LOG_INFO, LOG_TAG, __VA_ARGS__)
#define ALOGI_RETURN(...)                                            \
    {                                                                \
        __android_log_print(ANDROID_LOG_INFO, LOG_TAG, __VA_ARGS__); \
        return;                                                      \
    }
#define ALOGD(...) __android_log_print(ANDROID_LOG_DEBUG, LOG_TAG, __VA_ARGS__)
#define ALOGE(...) __android_log_print(ANDROID_LOG_ERROR, LOG_TAG, __VA_ARGS__)
#define ALOGE_RETURN(...)                                             \
    {                                                                 \
        __android_log_print(ANDROID_LOG_ERROR, LOG_TAG, __VA_ARGS__); \
        return -1;                                                    \
    }

#if LOG_LEVEL > LOG_LEVEL_INFO
#undef ALOGI
#undef ALOGI_RETURN
#define ALOGI(...)
#define ALOGI_RETURN(...)
#endif

#if LOG_LEVEL > LOG_LEVEL_DEBUG
#undef ALOGD
#define ALOGD(...)
#endif

#define _PASTE(x, y) x##y
#define PASTE(x, y) _PASTE(x, y)

class Tracer {
   public:
    Tracer(const char* _name, const char* _data): name(_name), data(_data) {}

    void begin_trace() {
        start_time = get_clock();
    }

    void end_trace() {
        end_time = get_clock();
        uint64_t freq = 1000000000;
#if defined(__aarch64__)
        asm volatile("mrs %0, cntfrq_el0" : "=r"(freq));
#endif
        __android_log_print(ANDROID_LOG_DEBUG, "Tracer",
                            "%s: spent %f ms %s", name,
                            ((double)(end_time - start_time)) * 1000 / freq, data);
    }

    ~Tracer() = default;

    int64_t get_clock() const {
#if defined(__aarch64__)
        // System timer of ARMv8 runs at a different frequency than the CPU's.
        // The frequency is fixed, typically in the range 1-50MHz.  It can be
        // read at CNTFRQ special register.  We assume the OS has set up
        // the virtual timer properly.
        int64_t val;
        asm volatile("mrs %0, cntvct_el0" : "=r"(val));
        return val;
#else
        struct timespec time;
        clock_gettime(CLOCK_MONOTONIC, &time);
        return time.tv_sec * 1000000000 + time.tv_nsec;
#endif
    }

   private:
    unsigned long long start_time = 0;
    unsigned long long end_time = 0;
    const char* name;
    const char* data;
};

#define TRACER(data) Tracer __tracer(__FUNCTION__, data)
#define TRACE_BEGIN() __tracer.begin_trace()
#define TRACE_END() __tracer.end_trace()

#if defined(ANDROID_SYSTEM)
#define ATRACE_NAME(name) \
    android::CloudScopedTrace PASTE(___tracer, __LINE__)(ATRACE_TAG, name)

// ATRACE_CALL is an ATRACE_NAME that uses the current function name.
#define ATRACE_CALL() ATRACE_NAME(__FUNCTION__)

namespace android {

class CloudScopedTrace {
   public:
    inline CloudScopedTrace(uint64_t tag, const char* name) : mTag(tag) {
        atrace_begin(mTag, name);
    }

    inline ~CloudScopedTrace() { atrace_end(mTag); }

   private:
    uint64_t mTag;
};

};  // namespace android

#else  // !ANDROID_SYSTEM

#define ATRACE_NAME(...)
#define ATRACE_CALL()

#endif  // ANDROID_SYSTEM

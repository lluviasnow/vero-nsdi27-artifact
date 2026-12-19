#define LOG_TAG "EglGPU"
#define LOG_LEVEL LOG_LEVEL_ERROR

#include "GPU.h"

#include <algorithm>
#include <atomic>
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <EGL/eglext_angle.h>
#include <EGL/eglplatform.h>
#include <GLES/egl.h>
#include <GLES/gl.h>
#include <GLES/glext.h>
#include <GLES/glplatform.h>
#include <GLES2/gl2.h>
#include <GLES2/gl2ext.h>
#include <GLES2/gl2platform.h>
#include <GLES3/gl3.h>
#include <GLES3/gl31.h>
#include <GLES3/gl32.h>
#include <GLES3/gl3ext.h>
#include <GLES3/gl3platform.h>

#include <ctime>
#include <sys/system_properties.h>

#include "Context.h"
#include "Log.h"
#include "Surface.h"
#include "Utils.h"
#include "renderer/MainRenderer.h"
#include "renderer/RenderThread.h"

struct FramePerfData {
    int64_t last_frame_time;
    int64_t last_fps_report_time;
    std::vector<double> frame_durations;  // 存储当前秒内的帧时长(ms)
    int frame_count;

    FramePerfData() : last_frame_time(0), last_fps_report_time(0), frame_count(0) {
        frame_durations.reserve(200);  // 预分配空间，避免频繁内存分配
    }
};

#include "renderer/RenderThread.h"

std::atomic<size_t> g_network_traffic(0);
std::atomic<size_t> g_original_size(0);
std::atomic<size_t> g_cache_hit_size(0);
std::atomic<size_t> g_cache_hit_count(0);
std::atomic<size_t> g_total_count(0);

EGLBoolean EglGPU::d_eglSwapBuffers_sync(void *context, EGLDisplay dpy,
                                         EGLSurface surface,
                                         uint64_t gbuffer_id, int width,
                                         int height, int hal_format) {
    auto *thread_context = (ThreadContext *)context;
    ProcessContext *process_context = thread_context->process_context.get();

    EglSurface *real_surface = process_context->surface_map[surface];

    if (real_surface == nullptr) {
        return EGL_FALSE;
    }
    GLContext *real_opengl_context = thread_context->opengl_context;

    if (real_surface != thread_context->cur_draw_surface) {
        ALOGD(
            "error! real_surface != thread_context->cur_draw_surface "
            "%llx %llx\n",
            (uint64_t)real_surface, (uint64_t)thread_context->cur_draw_surface);
    }

    real_surface->swap_gbuffer(context, gbuffer_id, width, height, hal_format);

    if (real_surface->sampler_num > 1) {
        real_opengl_context->draw_fbo0 = real_surface->gbuffer->sampler_fbo;
    } else {
        real_opengl_context->draw_fbo0 = real_surface->gbuffer->data_fbo;
    }

    if (thread_context->cur_read_surface != nullptr) {
        real_opengl_context->read_fbo0 =
            thread_context->cur_read_surface->gbuffer->data_fbo;
        glBindFramebuffer(GL_READ_FRAMEBUFFER, real_opengl_context->read_fbo0);
    }

    return EGL_TRUE;
}

void EglGPU::d_eglQueueBuffer(void *context, uint64_t gbuffer_id,
                              int is_composer) {
    auto *thread_context = (ThreadContext *)context;
    GLContext *opengl_context = thread_context->opengl_context;

    GraphicBuffer *gbuffer =
        MainRenderer::get_instance()->get_gbuffer_from_global_map(
            (uint64_t)gbuffer_id);

    if (gbuffer_id == 0 || gbuffer == nullptr) {
        ALOGE("error! context %llx queuebuffer id %llx not exist!\n",
              (uint64_t)opengl_context, (uint64_t)gbuffer_id);
        return;
    }

    if (gbuffer->sampler_num > 1) {
        if (opengl_context != NULL && opengl_context->enable_scissor == 1) {
            glDisable(GL_SCISSOR_TEST);
        }

        glBindFramebuffer(GL_READ_FRAMEBUFFER, gbuffer->sampler_fbo);
        glBindFramebuffer(GL_DRAW_FRAMEBUFFER, gbuffer->data_fbo);
        glBlitFramebuffer(0, 0, gbuffer->width, gbuffer->height, 0, 0,
                          gbuffer->width, gbuffer->height, GL_COLOR_BUFFER_BIT,
                          GL_NEAREST);
        if (opengl_context != NULL && opengl_context->enable_scissor == 1) {
            glEnable(GL_SCISSOR_TEST);
        }
        glBindFramebuffer(GL_DRAW_FRAMEBUFFER, opengl_context->draw_fbo0);
        glBindFramebuffer(GL_READ_FRAMEBUFFER, opengl_context->read_fbo0);
    }

    if (MainRenderer::get_instance()->static_context_values->composer_pid !=
            0 &&
        ((int)(gbuffer->gbuffer_id >> 32)) !=
            MainRenderer::get_instance()->static_context_values->composer_pid) {
        ALOGD("reverse gbuffer %llx\n", gbuffer->gbuffer_id);
        GraphicBuffer::reverse_gbuffer(gbuffer);
    }

    if (gbuffer->delete_sync != nullptr) {
        glDeleteSync(gbuffer->delete_sync);
    }

    gbuffer->delete_sync = gbuffer->data_sync;
    gbuffer->data_sync = glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0);
    gbuffer->is_writing = 0;

    thread_context->flow_controller.end_service();

    int64_t start = get_real_time();
    if (opengl_context->should_use_flush <=
        MainRenderer::COMPOSER_REFRESH_RATE) {
        glFinish();
        if (opengl_context->should_use_flush != -1 &&
            static_cast<double>(get_real_time() - start) <
                1000000. / MainRenderer::COMPOSER_REFRESH_RATE)
            opengl_context->should_use_flush++;
        else {
            opengl_context->should_use_flush = 0;
        }
    } else {
        glFlush();
        if (static_cast<double>(get_real_time() - start) > 1500)
            opengl_context->should_use_flush = -1;
    }

    MainRenderer::get_instance()->set_display_gbuffer(gbuffer);
}

// 建议的新打点方案：在 d_eglSwapBuffers 函数中进行性能监控
// 这里是真正的SwapBuffers调用点，更准确反映帧间隔

EGLBoolean EglGPU::d_eglSwapBuffers(void *context, EGLDisplay dpy,
                                    EGLSurface surface,
                                    uint64_t gbuffer_id, int width, int height,
                                    int hal_format, uint64_t remote_mem) {
    auto *thread_context = (ThreadContext *)context;
    ProcessContext *process_context = thread_context->process_context.get();

    EglSurface *real_surface = process_context->surface_map[surface];
    if (real_surface == nullptr) {
        ALOGE("real surface is null!");
        ALOGD("surface %lx real %lx dpy %lx server_swap_time %lld\n", surface,
              real_surface, dpy, server_swap_time);
        return EGL_FALSE;
    }

    ALOGD("#%llx swapbuffer real_surface %llx\n",
          thread_context->opengl_context, real_surface);

    // === 帧性能监控：在实际SwapBuffers调用前记录时间 ===
    int64_t swap_start_time = get_real_time();

    EGLBoolean ret = d_eglSwapBuffers_sync(context, dpy, surface, gbuffer_id,
                                           width, height, hal_format);

    // === 在SwapBuffers完成后立即记录时间 ===
    int64_t swap_end_time = get_real_time();

    // Opt-in measurement of remote-app swap completion. CLOCK_MONOTONIC
    // avoids wall-clock corrections; this is not a display presentation fence.
    char measurement_enabled[PROP_VALUE_MAX] = {};
    __system_property_get("debug.vero.measure", measurement_enabled);
    if (measurement_enabled[0] == '1') {
        struct timespec completed {};
        clock_gettime(CLOCK_MONOTONIC, &completed);
        const int64_t completed_us = int64_t(completed.tv_sec) * 1000000 + completed.tv_nsec / 1000;
        ALOGE("VERO_MEASURE surface=%llx completed_us=%lld ok=%d",
              (unsigned long long)real_surface, (long long)completed_us, ret == EGL_TRUE);
    }

    // 计算帧间隔（从上次SwapBuffers完成到这次开始的时间）
    if (real_surface->last_frame_time > 0) {
        double frame_interval_ms = (swap_start_time - real_surface->last_frame_time) / 1000.0;
        real_surface->frame_durations.push_back(frame_interval_ms);
    }

    // 记录SwapBuffers本身的耗时（可选）
    double swap_duration_ms = (swap_end_time - swap_start_time) / 1000.0;

    // 初始化FPS统计时间
    if (real_surface->last_fps_report_time == 0) {
        real_surface->last_fps_report_time = swap_end_time;
    }

    real_surface->last_frame_time = swap_end_time;  // 用SwapBuffers完成时间作为基准
    real_surface->frame_count++;

    // 每秒输出一次FPS和帧间隔数据
    if (swap_end_time - real_surface->last_fps_report_time >= 1000000) {  // 1秒
        double elapsed_seconds = (swap_end_time - real_surface->last_fps_report_time) / 1000000.0;
        double fps = real_surface->frame_count / elapsed_seconds;

        // Calculate traffic stats
        size_t total_bytes = g_network_traffic.exchange(0);
        size_t total_ori_bytes = g_original_size.exchange(0);
        size_t hit_bytes = g_cache_hit_size.exchange(0);
        size_t hit_count = g_cache_hit_count.exchange(0);
        size_t total_cnt = g_total_count.exchange(0);

        double bandwidth_mb = total_bytes / (1024.0 * 1024.0) / elapsed_seconds;
        double avg_frame_size_kb = (total_bytes / 1024.0) / real_surface->frame_count;
        
        double hit_rate_count = total_cnt > 0 ? (double)hit_count / total_cnt * 100.0 : 0.0;
        double hit_rate_data = total_ori_bytes > 0 ? (double)hit_bytes / total_ori_bytes * 100.0 : 0.0;
        double overall_ratio = total_ori_bytes > 0 ? (double)total_bytes / total_ori_bytes : 0.0;

        // 计算帧间隔统计信息
        if (!real_surface->frame_durations.empty()) {
            double min_interval = *std::min_element(real_surface->frame_durations.begin(),
                                                    real_surface->frame_durations.end());
            double max_interval = *std::max_element(real_surface->frame_durations.begin(),
                                                    real_surface->frame_durations.end());
            double sum = 0;
            for (double duration : real_surface->frame_durations) {
                sum += duration;
            }
            double avg_interval = sum / real_surface->frame_durations.size();

            // 输出统计摘要（更简洁）
            ALOGE("Surface %llx FPS: %.2f, Bandwidth: %.2f MB/s, AvgFrameSize: %.2f KB, CacheHit(Count): %.2f%%, CacheHit(Data): %.2f%%, OverallRatio: %.4f, Frame intervals(ms) - Avg: %.2f, Min: %.2f, Max: %.2f, Count: %zu",
                  (uint64_t)real_surface, fps, bandwidth_mb, avg_frame_size_kb, hit_rate_count, hit_rate_data, overall_ratio, avg_interval, min_interval, max_interval,
                  real_surface->frame_durations.size());

            // 可选：输出详细的帧间隔数组（调试时使用）
            std::string durations_str = "Frame intervals(ms): [";
            for (size_t i = 0; i < real_surface->frame_durations.size(); ++i) {
                durations_str += std::to_string(real_surface->frame_durations[i]);
                if (i < real_surface->frame_durations.size() - 1) {
                    durations_str += ", ";
                }
            }
            durations_str += "]";
            ALOGE("Surface %llx %s", (uint64_t)real_surface, durations_str.c_str());
        }

        // 重置计数器
        real_surface->frame_count = 0;
        real_surface->frame_durations.clear();
        real_surface->last_fps_report_time = swap_end_time;
    }
    // === 帧性能监控结束 ===

    int64_t now_time = get_real_time();

    if (ret == EGL_TRUE) {
        thread_context->remote_mem = remote_mem;
    }

    // 原有的刷新率计算逻辑保持不变
    // Calculate the refresh rate of the screen
    if (now_time - real_surface->last_calc_time > 1000000 &&
        real_surface->last_calc_time != 0) {
        double hz = real_surface->now_screen_hz * 1000000.0 /
                    (now_time - real_surface->last_calc_time);
        ALOGE("%llx surface draw %.2lfHz COMPOSER_REFRESH_RATE %d\n",
              (uint64_t)real_surface, hz, MainRenderer::COMPOSER_REFRESH_RATE);
        real_surface->now_screen_hz = 0;

        real_surface->last_calc_time = now_time;
        if (hz > 132.0) {
            MainRenderer::COMPOSER_REFRESH_RATE = 144;
        } else if (hz > 105.0) {
            MainRenderer::COMPOSER_REFRESH_RATE = 120;
        } else if (hz > 82.5) {
            MainRenderer::COMPOSER_REFRESH_RATE = 90;
        } else if (hz > 67.5) {
            MainRenderer::COMPOSER_REFRESH_RATE = 75;
        } else {
            MainRenderer::COMPOSER_REFRESH_RATE = 60;
        }
    } else if (real_surface->last_calc_time == 0) {
        real_surface->last_calc_time = now_time;
        real_surface->now_screen_hz = 0;
    }

    real_surface->now_screen_hz += 1;
    return ret;
}

EGLBoolean EglGPU::d_eglSwapInterval(void *context, EGLDisplay dpy,
                                     EGLint interval) {
    return EGL_TRUE;
}

EGLBoolean EglGPU::d_eglBindTexImage(void *context, EGLDisplay dpy,
                                     EGLSurface surface, EGLint buffer) {
    return EGL_FALSE;
}

EGLBoolean EglGPU::d_eglReleaseTexImage(void *context, EGLDisplay dpy,
                                        EGLSurface surface, EGLint buffer) {
    return EGL_FALSE;
}

void EglGPU::d_eglSetGraphicBufferID(void *context, EGLSurface draw,
                                     uint64_t gbuffer_id) {}

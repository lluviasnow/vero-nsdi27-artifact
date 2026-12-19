//
// Created by Wei Liu on 2022/11/25.
//
#ifndef IN_APP_TEST_EGL_FUNCTION_ID_H
#define IN_APP_TEST_EGL_FUNCTION_ID_H

#include <string>
#include <unordered_map>

enum {
    FUNID_eglMakeCurrent = 1,
    FUNID_eglSwapBuffers_sync,
    FUNID_eglWaitGL,
    FUNID_eglWaitNative,
    FUNID_eglWaitClient,
    FUNID_eglClientWaitSync,
    FUNID_eglGetSyncAttrib,
    FUNID_eglChooseConfig,
    FUNID_eglCreatePbufferSurface,
    FUNID_eglCreateWindowSurface,
    FUNID_eglCreateContext,
    FUNID_eglDestroyContext,
    FUNID_eglDestroySurface,
    FUNID_eglTerminate,
    FUNID_eglIamComposer,
    FUNID_eglGetDisplay,
    FUNID_eglBindTexImage,
    FUNID_eglReleaseTexImage,
    FUNID_eglSurfaceAttrib,
    FUNID_eglSwapInterval,
    FUNID_eglReleaseThread,
    FUNID_eglCreateSync,
    FUNID_eglDestroySync,
    FUNID_eglCreateImage,
    FUNID_eglDestroyImage,
    FUNID_eglWaitSync,
    FUNID_eglGetNativeClientBufferANDROID,
    FUNID_eglSwapBuffers,
    FUNID_eglQueueBuffer,
    FUNID_eglTP,
    FUNID_eglTerminateThread,
    FUNID_eglSetGraphicBufferID,
    FUNID_eglGetGBufferType,
    FUNID_eglFenceWaitSync,
    FUNID_eglFenceSetSync,
    FUNID_eglGBufferDestroy,
    FUNID_EGL_END,
};

extern std::string egl_id_name_map[FUNID_EGL_END - 1];

#define EXPRESS_GPU_FUN_ID ((unsigned long long)1)
#define PARA_NUM_MIN_eglMakeCurrent (0)
#define PARA_NUM_MIN_eglSwapBuffers_sync (0)
#define PARA_NUM_MIN_eglWaitGL (0)
#define PARA_NUM_MIN_eglWaitNative (0)
#define PARA_NUM_MIN_eglWaitClient (0)
#define PARA_NUM_MIN_eglClientWaitSync (0)
#define PARA_NUM_MIN_eglGetSyncAttrib (0)
#define PARA_NUM_MIN_eglGetEGLConfigParam (0)
#define PARA_NUM_MIN_eglGetEGLConfigs (0)
#define PARA_NUM_MIN_eglChooseConfig (0)
#define PARA_NUM_MIN_eglCreatePbufferSurface (0)
#define PARA_NUM_MIN_eglCreateWindowSurface (0)
#define PARA_NUM_MIN_eglCreateContext (0)
#define PARA_NUM_MIN_eglDestroyContext (0)
#define PARA_NUM_MIN_eglDestroySurface (0)
#define PARA_NUM_MIN_eglTerminate (0)
#define PARA_NUM_MIN_eglIamComposer (0)
#define PARA_NUM_MIN_eglGetDisplay (0)
#define PARA_NUM_MIN_eglBindTexImage (0)
#define PARA_NUM_MIN_eglReleaseTexImage (0)
#define PARA_NUM_MIN_eglSurfaceAttrib (0)
#define PARA_NUM_MIN_eglSwapInterval (0)
#define PARA_NUM_MIN_eglReleaseThread (0)
#define PARA_NUM_MIN_eglCreateSync (0)
#define PARA_NUM_MIN_eglDestroySync (0)
// image
// create的地方和使用的地方很可能不在一个线程上，所以这个要进行同步操作，同时也需要flush
//--更新：不需要了，假如真的是第一次创建创建的，那会去调用getType来进行同步
#define PARA_NUM_MIN_eglCreateImage (0)
#define PARA_NUM_MIN_eglDestroyImage (0)
#define PARA_NUM_MIN_eglWaitSync (0)
#define PARA_NUM_MIN_eglGetNativeClientBufferANDROID (0)
#define PARA_NUM_MIN_eglSwapBuffers (0)
// #define FUNID_eglQueueBuffer ((EXPRESS_GPU_FUN_ID << 32u) + (((unsigned long
// long)0x1) << 24u) + 10043)
#define PARA_NUM_MIN_eglQueueBuffer (0)
#define PARA_NUM_MIN_eglTP (0)
#define PARA_NUM_MIN_eglSetGraphicBufferID (0)
#define PARA_NUM_MIN_eglGetGBufferType (0)
#endif  // IN_APP_TEST_EGL_FUNCTION_ID_H

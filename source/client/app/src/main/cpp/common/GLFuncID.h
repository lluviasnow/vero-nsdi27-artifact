//
// Created by Wei Liu on 2022/11/25.
//
#ifndef IN_APP_TEST_GL_FUNCTION_ID_H
#define IN_APP_TEST_GL_FUNCTION_ID_H
#include "EglFuncID.h"
enum {
    FUNID_glClientWaitSync = FUNID_EGL_END,
    FUNID_glTestInt1,
    FUNID_glTestInt2,
    FUNID_glTestInt3,
    FUNID_glTestInt4,
    FUNID_glTestInt5,
    FUNID_glTestInt6,
    FUNID_glTestPointer1,
    FUNID_glTestPointer2,
    FUNID_glTestPointer4,
    FUNID_glTestString,
    FUNID_glIsBuffer,
    FUNID_glIsEnabled,
    FUNID_glIsFramebuffer,
    FUNID_glIsProgram,
    FUNID_glIsRenderbuffer,
    FUNID_glIsShader,
    FUNID_glIsTexture,
    FUNID_glIsQuery,
    FUNID_glIsVertexArray,
    FUNID_glIsSampler,
    FUNID_glIsTransformFeedback,
    FUNID_glIsSync,
    FUNID_glGetError,
    FUNID_glGetString_special,
    FUNID_glGetStringi_special,
    FUNID_glCheckFramebufferStatus,
    FUNID_glQueryMatrixxOES,
    FUNID_glGetFramebufferAttachmentParameteriv,
    FUNID_glGetProgramInfoLog,
    FUNID_glGetRenderbufferParameteriv,
    FUNID_glGetShaderInfoLog,
    FUNID_glGetShaderPrecisionFormat,
    FUNID_glGetShaderSource,
    FUNID_glGetTexParameterfv,
    FUNID_glGetTexParameteriv,
    FUNID_glGetQueryiv,
    FUNID_glGetQueryObjectuiv,
    FUNID_glGetTransformFeedbackVarying,
    FUNID_glGetActiveUniformsiv,
    FUNID_glGetActiveUniformBlockiv,
    FUNID_glGetActiveUniformBlockName,
    FUNID_glGetSamplerParameteriv,
    FUNID_glGetSamplerParameterfv,
    FUNID_glGetProgramBinary,
    FUNID_glGetInternalformativ,
    FUNID_glGetClipPlanexOES,
    FUNID_glGetFixedvOES,
    FUNID_glGetTexEnvxvOES,
    FUNID_glGetTexParameterxvOES,
    FUNID_glGetLightxvOES,
    FUNID_glGetMaterialxvOES,
    FUNID_glGetTexGenxvOES,
    FUNID_glGetFramebufferParameteriv,
    FUNID_glGetProgramInterfaceiv,
    FUNID_glGetProgramResourceName,
    FUNID_glGetProgramResourceiv,
    FUNID_glGetProgramPipelineiv,
    FUNID_glGetProgramPipelineInfoLog,
    FUNID_glGetMultisamplefv,
    FUNID_glGetTexLevelParameteriv,
    FUNID_glGetTexLevelParameterfv,
    FUNID_glGetSynciv,
    FUNID_glGetAttribLocation,
    FUNID_glGetUniformLocation,
    FUNID_glGetFragDataLocation,
    FUNID_glGetUniformBlockIndex,
    FUNID_glGetProgramResourceIndex,
    FUNID_glGetProgramResourceLocation,
    FUNID_glGetActiveAttrib,
    FUNID_glGetActiveUniform,
    FUNID_glGetAttachedShaders,
    FUNID_glGetProgramiv,
    FUNID_glGetShaderiv,
    FUNID_glGetUniformfv,
    FUNID_glGetUniformiv,
    FUNID_glGetUniformuiv,
    FUNID_glGetUniformIndices,
    FUNID_glGetVertexAttribfv,
    FUNID_glGetVertexAttribiv,
    FUNID_glGetVertexAttribIiv,
    FUNID_glGetVertexAttribIuiv,
    FUNID_glGetBufferParameteriv,
    FUNID_glGetBufferParameteri64v,
    FUNID_glGetBooleanv,
    FUNID_glGetBooleani_v,
    FUNID_glGetFloatv,
    FUNID_glGetIntegerv,
    FUNID_glGetIntegeri_v,
    FUNID_glGetInteger64v,
    FUNID_glGetInteger64i_v,
    FUNID_glMapBufferRange_read,
    FUNID_glReadPixels_without_bound,
    FUNID_glTestPointer3,
    FUNID_glProgramBinary_special,
    FUNID_glCreateShaderProgramv,
    FUNID_glLinkProgram_special,
    FUNID_glReadGraphicBuffer,
    FUNID_glGetStaticValues,
    FUNID_glGetProgramDataSize,
    FUNID_glGetProgramData,
    FUNID_glSync,
    // GL_SYNC_DELIMITER
    FUNID_glFlush,
    FUNID_glFinish,
    FUNID_glBeginQuery,
    FUNID_glEndQuery,
    FUNID_glViewport,
    FUNID_glTexStorage2D,
    FUNID_glTexStorage3D,
    FUNID_glTexImage2D_with_bound,
    FUNID_glTexSubImage2D_with_bound,
    FUNID_glTexImage3D_with_bound,
    FUNID_glTexSubImage3D_with_bound,
    FUNID_glReadPixels_with_bound,
    FUNID_glCompressedTexImage2D_with_bound,
    FUNID_glCompressedTexSubImage2D_with_bound,
    FUNID_glCompressedTexImage3D_with_bound,
    FUNID_glCompressedTexSubImage3D_with_bound,
    FUNID_glCopyTexImage2D,
    FUNID_glCopyTexSubImage2D,
    FUNID_glCopyTexSubImage3D,
    FUNID_glVertexAttribPointer_with_bound,
    FUNID_glVertexAttribPointer_offset,
    FUNID_glMapBufferRange_write,
    FUNID_glUnmapBuffer_special,
    FUNID_glWaitSync,
    FUNID_glShaderBinary,
    FUNID_glDrawBuffers,
    FUNID_glDrawArrays_origin,
    FUNID_glDrawArraysInstanced_origin,
    FUNID_glDrawElementsInstanced_with_bound,
    FUNID_glDrawElements_with_bound,
    FUNID_glDrawRangeElements_with_bound,
    FUNID_glTestIntAsyn,
    FUNID_glPrintfAsyn,
    FUNID_glEGLImageTargetTexture2DOES,
    FUNID_glEGLImageTargetRenderbufferStorageOES,
    FUNID_glGenBuffers,
    FUNID_glGenRenderbuffers,
    FUNID_glGenTextures,
    FUNID_glGenSamplers,
    FUNID_glCreateProgram,
    FUNID_glCreateShader,
    FUNID_glFenceSync,
    FUNID_glGenFramebuffers,
    FUNID_glGenProgramPipelines,
    FUNID_glGenTransformFeedbacks,
    FUNID_glGenVertexArrays,
    FUNID_glGenQueries,
    FUNID_glDeleteBuffers_origin,
    FUNID_glDeleteRenderbuffers,
    FUNID_glDeleteTextures,
    FUNID_glDeleteSamplers,
    FUNID_glDeleteProgram_origin,
    FUNID_glDeleteShader,
    FUNID_glDeleteSync,
    FUNID_glDeleteFramebuffers,
    FUNID_glDeleteProgramPipelines,
    FUNID_glDeleteTransformFeedbacks,
    FUNID_glDeleteVertexArrays_origin,
    FUNID_glDeleteQueries,
    FUNID_glPixelStorei_origin,
    FUNID_glDisableVertexAttribArray_origin,
    FUNID_glEnableVertexAttribArray_origin,
    FUNID_glReadBuffer_special,
    FUNID_glVertexAttribDivisor_origin,
    FUNID_glShaderSource_special,
    FUNID_glVertexAttribIPointer_with_bound,
    FUNID_glVertexAttribIPointer_offset,
    FUNID_glBindVertexArray_special,
    FUNID_glBindBuffer_origin,
    FUNID_glBeginTransformFeedback,
    FUNID_glEndTransformFeedback,
    FUNID_glPauseTransformFeedback,
    FUNID_glResumeTransformFeedback,
    FUNID_glBindBufferRange,
    FUNID_glBindBufferBase,
    FUNID_glBindTexture,
    FUNID_glBindRenderbuffer,
    FUNID_glBindSampler,
    FUNID_glBindFramebuffer,
    FUNID_glBindProgramPipeline,
    FUNID_glBindTransformFeedback,
    FUNID_glActiveTexture,
    FUNID_glAttachShader,
    FUNID_glBlendColor,
    FUNID_glBlendEquation,
    FUNID_glBlendEquationSeparate,
    FUNID_glBlendFunc,
    FUNID_glBlendFuncSeparate,
    FUNID_glClear,
    FUNID_glClearColor,
    FUNID_glClearDepthf,
    FUNID_glClearStencil,
    FUNID_glColorMask,
    FUNID_glCompileShader,
    FUNID_glCullFace,
    FUNID_glDepthFunc,
    FUNID_glDepthMask,
    FUNID_glDepthRangef,
    FUNID_glDetachShader,
    FUNID_glDisable,
    FUNID_glEnable,
    FUNID_glFramebufferRenderbuffer,
    FUNID_glFramebufferTexture2D,
    FUNID_glFrontFace,
    FUNID_glGenerateMipmap,
    FUNID_glHint,
    FUNID_glLineWidth,
    FUNID_glPolygonOffset,
    FUNID_glReleaseShaderCompiler,
    FUNID_glRenderbufferStorage,
    FUNID_glSampleCoverage,
    FUNID_glScissor,
    FUNID_glStencilFunc,
    FUNID_glStencilFuncSeparate,
    FUNID_glStencilMask,
    FUNID_glStencilMaskSeparate,
    FUNID_glStencilOp,
    FUNID_glStencilOpSeparate,
    FUNID_glTexParameterf,
    FUNID_glTexParameteri,
    FUNID_glUniform1f,
    FUNID_glUniform1i,
    FUNID_glUniform2f,
    FUNID_glUniform2i,
    FUNID_glUniform3f,
    FUNID_glUniform3i,
    FUNID_glUniform4f,
    FUNID_glUniform4i,
    FUNID_glUseProgram,
    FUNID_glValidateProgram,
    FUNID_glVertexAttrib1f,
    FUNID_glVertexAttrib2f,
    FUNID_glVertexAttrib3f,
    FUNID_glVertexAttrib4f,
    FUNID_glBlitFramebuffer,
    FUNID_glRenderbufferStorageMultisample,
    FUNID_glFramebufferTextureLayer,
    FUNID_glVertexAttribI4i,
    FUNID_glVertexAttribI4ui,
    FUNID_glUniform1ui,
    FUNID_glUniform2ui,
    FUNID_glUniform3ui,
    FUNID_glUniform4ui,
    FUNID_glClearBufferfi,
    FUNID_glCopyBufferSubData,
    FUNID_glUniformBlockBinding,
    FUNID_glSamplerParameteri,
    FUNID_glSamplerParameterf,
    FUNID_glProgramParameteri,
    FUNID_glAlphaFuncxOES,
    FUNID_glClearColorxOES,
    FUNID_glClearDepthxOES,
    FUNID_glColor4xOES,
    FUNID_glDepthRangexOES,
    FUNID_glFogxOES,
    FUNID_glFrustumxOES,
    FUNID_glLightModelxOES,
    FUNID_glLightxOES,
    FUNID_glLineWidthxOES,
    FUNID_glMaterialxOES,
    FUNID_glMultiTexCoord4xOES,
    FUNID_glNormal3xOES,
    FUNID_glOrthoxOES,
    FUNID_glPointSizexOES,
    FUNID_glPolygonOffsetxOES,
    FUNID_glRotatexOES,
    FUNID_glScalexOES,
    FUNID_glTexEnvxOES,
    FUNID_glTranslatexOES,
    FUNID_glPointParameterxOES,
    FUNID_glSampleCoveragexOES,
    FUNID_glTexGenxOES,
    FUNID_glClearDepthfOES,
    FUNID_glDepthRangefOES,
    FUNID_glFrustumfOES,
    FUNID_glOrthofOES,
    FUNID_glRenderbufferStorageMultisampleEXT,
    FUNID_glUseProgramStages,
    FUNID_glActiveShaderProgram,
    FUNID_glProgramUniform1i,
    FUNID_glProgramUniform2i,
    FUNID_glProgramUniform3i,
    FUNID_glProgramUniform4i,
    FUNID_glProgramUniform1ui,
    FUNID_glProgramUniform2ui,
    FUNID_glProgramUniform3ui,
    FUNID_glProgramUniform4ui,
    FUNID_glProgramUniform1f,
    FUNID_glProgramUniform2f,
    FUNID_glProgramUniform3f,
    FUNID_glProgramUniform4f,
    FUNID_glTransformFeedbackVaryings,
    FUNID_glTexParameterfv,
    FUNID_glTexParameteriv,
    FUNID_glUniform1fv,
    FUNID_glUniform1iv,
    FUNID_glUniform2fv,
    FUNID_glUniform2iv,
    FUNID_glUniform3fv,
    FUNID_glUniform3iv,
    FUNID_glUniform4fv,
    FUNID_glUniform4iv,
    FUNID_glVertexAttrib1fv,
    FUNID_glVertexAttrib2fv,
    FUNID_glVertexAttrib3fv,
    FUNID_glVertexAttrib4fv,
    FUNID_glUniformMatrix2fv,
    FUNID_glUniformMatrix3fv,
    FUNID_glUniformMatrix4fv,
    FUNID_glUniformMatrix2x3fv,
    FUNID_glUniformMatrix3x2fv,
    FUNID_glUniformMatrix2x4fv,
    FUNID_glUniformMatrix4x2fv,
    FUNID_glUniformMatrix3x4fv,
    FUNID_glUniformMatrix4x3fv,
    FUNID_glVertexAttribI4iv,
    FUNID_glVertexAttribI4uiv,
    FUNID_glUniform1uiv,
    FUNID_glUniform2uiv,
    FUNID_glUniform3uiv,
    FUNID_glUniform4uiv,
    FUNID_glClearBufferiv,
    FUNID_glClearBufferuiv,
    FUNID_glClearBufferfv,
    FUNID_glSamplerParameteriv,
    FUNID_glSamplerParameterfv,
    FUNID_glInvalidateFramebuffer,
    FUNID_glInvalidateSubFramebuffer,
    FUNID_glClipPlanexOES,
    FUNID_glFogxvOES,
    FUNID_glLightModelxvOES,
    FUNID_glLightxvOES,
    FUNID_glLoadMatrixxOES,
    FUNID_glMaterialxvOES,
    FUNID_glMultMatrixxOES,
    FUNID_glPointParameterxvOES,
    FUNID_glTexEnvxvOES,
    FUNID_glClipPlanefOES,
    FUNID_glTexGenxvOES,
    FUNID_glProgramUniform1iv,
    FUNID_glProgramUniform2iv,
    FUNID_glProgramUniform3iv,
    FUNID_glProgramUniform4iv,
    FUNID_glProgramUniform1uiv,
    FUNID_glProgramUniform2uiv,
    FUNID_glProgramUniform3uiv,
    FUNID_glProgramUniform4uiv,
    FUNID_glProgramUniform1fv,
    FUNID_glProgramUniform2fv,
    FUNID_glProgramUniform3fv,
    FUNID_glProgramUniform4fv,
    FUNID_glProgramUniformMatrix2fv,
    FUNID_glProgramUniformMatrix3fv,
    FUNID_glProgramUniformMatrix4fv,
    FUNID_glProgramUniformMatrix2x3fv,
    FUNID_glProgramUniformMatrix3x2fv,
    FUNID_glProgramUniformMatrix2x4fv,
    FUNID_glProgramUniformMatrix4x2fv,
    FUNID_glProgramUniformMatrix3x4fv,
    FUNID_glProgramUniformMatrix4x3fv,
    FUNID_glBindAttribLocation,
    FUNID_glTexEnvf,
    FUNID_glTexEnvi,
    FUNID_glTexEnvx,
    FUNID_glTexParameterx,
    FUNID_glShadeModel,
    FUNID_glDrawTexiOES,
    FUNID_glVertexAttribIPointer_without_bound,
    FUNID_glVertexAttribPointer_without_bound,
    FUNID_glDrawElements_without_bound,
    FUNID_glDrawElementsInstanced_without_bound,
    FUNID_glDrawRangeElements_without_bound,
    FUNID_glFlushMappedBufferRange_special,
    FUNID_glBufferData_custom,
    FUNID_glBufferSubData_custom,
    FUNID_glCompressedTexImage2D_without_bound,
    FUNID_glCompressedTexSubImage2D_without_bound,
    FUNID_glCompressedTexImage3D_without_bound,
    FUNID_glCompressedTexSubImage3D_without_bound,
    FUNID_glTexImage2D_without_bound,
    FUNID_glTexImage3D_without_bound,
    FUNID_glTexSubImage2D_without_bound,
    FUNID_glTexSubImage3D_without_bound,
    FUNID_glPrintf,
    FUNID_glBindEGLImage,
    FUNID_glGraphicBufferData,
    FUNID_glBindImageTexture,
    FUNID_glBindVertexBuffer,
    FUNID_glVertexAttribFormat,
    FUNID_glVertexAttribIFormat,
    FUNID_glVertexAttribBinding,
    FUNID_glDispatchCompute,
    FUNID_glDispatchComputeIndirect,
    FUNID_glMemoryBarrier,
    FUNID_glMemoryBarrierByRegion,
    FUNID_glFramebufferParameteri,
    FUNID_glSampleMaski,
    FUNID_glTexStorage2DMultisample,
    FUNID_glValidateProgramPipeline,
    FUNID_glVertexBindingDivisor,
    FUNID_glDrawArraysIndirect_with_bound,
    FUNID_glDrawArraysIndirect_without_bound,
    FUNID_glDrawElementsIndirect_with_bound,
    FUNID_glDrawElementsIndirect_without_bound,
    FUNID_glDiscardFramebufferEXT,
    FUNID_glTexBuffer,
    FUNID_glTexBufferRange,
    FUNID_glColorMaski,
    FUNID_glBlendFuncSeparatei,
    FUNID_glBlendEquationSeparatei,
    FUNID_END_GL,
};

extern std::string gl_id_name_map[FUNID_END_GL - FUNID_EGL_END];

#define EXPRESS_GPU_FUN_ID ((unsigned long long)1)
#define PARA_NUM_MIN_glClientWaitSync (0)
#define PARA_NUM_MIN_glTestInt1 (0)
#define PARA_NUM_MIN_glTestInt2 (0)
#define PARA_NUM_MIN_glTestInt3 (0)
#define PARA_NUM_MIN_glTestInt4 (0)
#define PARA_NUM_MIN_glTestInt5 (0)
#define PARA_NUM_MIN_glTestInt6 (0)
#define PARA_NUM_MIN_glTestPointer1 (0)
#define PARA_NUM_MIN_glTestPointer2 (0)
#define PARA_NUM_MIN_glTestPointer4 (0)
#define PARA_NUM_MIN_glTestString (0)
#define PARA_NUM_MIN_glIsBuffer (0)
#define PARA_NUM_MIN_glIsEnabled (0)
#define PARA_NUM_MIN_glIsFramebuffer (0)
#define PARA_NUM_MIN_glIsProgram (0)
#define PARA_NUM_MIN_glIsRenderbuffer (0)
#define PARA_NUM_MIN_glIsShader (0)
#define PARA_NUM_MIN_glIsTexture (0)
#define PARA_NUM_MIN_glIsQuery (0)
#define PARA_NUM_MIN_glIsVertexArray (0)
#define PARA_NUM_MIN_glIsSampler (0)
#define PARA_NUM_MIN_glIsTransformFeedback (0)
#define PARA_NUM_MIN_glIsSync (0)
#define PARA_NUM_MIN_glGetError (0)
#define PARA_NUM_MIN_glGetString_special (0)
#define PARA_NUM_MIN_glGetStringi_special (0)
#define PARA_NUM_MIN_glCheckFramebufferStatus (0)
#define PARA_NUM_MIN_glQueryMatrixxOES (0)
#define PARA_NUM_MIN_glGetFramebufferAttachmentParameteriv (0)
#define PARA_NUM_MIN_glGetProgramInfoLog (0)
#define PARA_NUM_MIN_glGetRenderbufferParameteriv (0)
#define PARA_NUM_MIN_glGetShaderInfoLog (0)
#define PARA_NUM_MIN_glGetShaderPrecisionFormat (0)
#define PARA_NUM_MIN_glGetShaderSource (0)
#define PARA_NUM_MIN_glGetTexParameterfv (0)
#define PARA_NUM_MIN_glGetTexParameteriv (0)
#define PARA_NUM_MIN_glGetQueryiv (0)
#define PARA_NUM_MIN_glGetQueryObjectuiv (0)
#define PARA_NUM_MIN_glGetTransformFeedbackVarying (0)
#define PARA_NUM_MIN_glGetActiveUniformsiv (0)
#define PARA_NUM_MIN_glGetActiveUniformBlockiv (0)
#define PARA_NUM_MIN_glGetActiveUniformBlockName (0)
#define PARA_NUM_MIN_glGetSamplerParameteriv (0)
#define PARA_NUM_MIN_glGetSamplerParameterfv (0)
#define PARA_NUM_MIN_glGetProgramBinary (0)
#define PARA_NUM_MIN_glGetInternalformativ (0)
#define PARA_NUM_MIN_glGetClipPlanexOES (0)
#define PARA_NUM_MIN_glGetFixedvOES (0)
#define PARA_NUM_MIN_glGetTexEnvxvOES (0)
#define PARA_NUM_MIN_glGetTexParameterxvOES (0)
#define PARA_NUM_MIN_glGetLightxvOES (0)
#define PARA_NUM_MIN_glGetMaterialxvOES (0)
#define PARA_NUM_MIN_glGetTexGenxvOES (0)
#define PARA_NUM_MIN_glGetFramebufferParameteriv (0)
#define PARA_NUM_MIN_glGetProgramInterfaceiv (0)
#define PARA_NUM_MIN_glGetProgramResourceName (0)
#define PARA_NUM_MIN_glGetProgramResourceiv (0)
#define PARA_NUM_MIN_glGetProgramPipelineiv (0)
#define PARA_NUM_MIN_glGetProgramPipelineInfoLog (0)
#define PARA_NUM_MIN_glGetMultisamplefv (0)
#define PARA_NUM_MIN_glGetTexLevelParameteriv (0)
#define PARA_NUM_MIN_glGetTexLevelParameterfv (0)
#define PARA_NUM_MIN_glGetSynciv (0)
#define PARA_NUM_MIN_glGetAttribLocation (0)
#define PARA_NUM_MIN_glGetUniformLocation (0)
#define PARA_NUM_MIN_glGetFragDataLocation (0)
#define PARA_NUM_MIN_glGetUniformBlockIndex (0)
#define PARA_NUM_MIN_glGetProgramResourceIndex (0)
#define PARA_NUM_MIN_glGetProgramResourceLocation (0)
#define PARA_NUM_MIN_glGetActiveAttrib (0)
#define PARA_NUM_MIN_glGetActiveUniform (0)
#define PARA_NUM_MIN_glGetAttachedShaders (0)
#define PARA_NUM_MIN_glGetProgramiv (0)
#define PARA_NUM_MIN_glGetShaderiv (0)
#define PARA_NUM_MIN_glGetUniformfv (0)
#define PARA_NUM_MIN_glGetUniformiv (0)
#define PARA_NUM_MIN_glGetUniformuiv (0)
#define PARA_NUM_MIN_glGetUniformIndices (0)
#define PARA_NUM_MIN_glGetVertexAttribfv (0)
#define PARA_NUM_MIN_glGetVertexAttribiv (0)
#define PARA_NUM_MIN_glGetVertexAttribIiv (0)
#define PARA_NUM_MIN_glGetVertexAttribIuiv (0)
#define PARA_NUM_MIN_glGetBufferParameteriv (0)
#define PARA_NUM_MIN_glGetBufferParameteri64v (0)
#define PARA_NUM_MIN_glGetBooleanv (0)
#define PARA_NUM_MIN_glGetBooleani_v (0)
#define PARA_NUM_MIN_glGetFloatv (0)
#define PARA_NUM_MIN_glGetIntegerv (0)
#define PARA_NUM_MIN_glGetIntegeri_v (0)
#define PARA_NUM_MIN_glGetInteger64v (0)
#define PARA_NUM_MIN_glGetInteger64i_v (0)
#define PARA_NUM_MIN_glMapBufferRange_read (0)
#define PARA_NUM_MIN_glReadPixels_without_bound (0)
#define PARA_NUM_MIN_glTestPointer3 (0)
#define PARA_NUM_MIN_glFlush (0)
#define PARA_NUM_MIN_glFinish (0)
#define PARA_NUM_MIN_glBeginQuery (0)
#define PARA_NUM_MIN_glEndQuery (0)
#define PARA_NUM_MIN_glViewport (0)
#define PARA_NUM_MIN_glTexStorage2D (0)
#define PARA_NUM_MIN_glTexStorage3D (0)
#define PARA_NUM_MIN_glTexImage2D_with_bound (0)
#define PARA_NUM_MIN_glTexSubImage2D_with_bound (0)
#define PARA_NUM_MIN_glTexImage3D_with_bound (0)
#define PARA_NUM_MIN_glTexSubImage3D_with_bound (0)
#define PARA_NUM_MIN_glReadPixels_with_bound (0)
#define PARA_NUM_MIN_glCompressedTexImage2D_with_bound (0)
#define PARA_NUM_MIN_glCompressedTexSubImage2D_with_bound (0)
#define PARA_NUM_MIN_glCompressedTexImage3D_with_bound (0)
#define PARA_NUM_MIN_glCompressedTexSubImage3D_with_bound (0)
#define PARA_NUM_MIN_glCopyTexImage2D (0)
#define PARA_NUM_MIN_glCopyTexSubImage2D (0)
#define PARA_NUM_MIN_glCopyTexSubImage3D (0)
#define PARA_NUM_MIN_glVertexAttribPointer_with_bound (0)
#define PARA_NUM_MIN_glVertexAttribPointer_offset (0)
#define PARA_NUM_MIN_glMapBufferRange_write (0)
#define PARA_NUM_MIN_glUnmapBuffer_special (0)
#define PARA_NUM_MIN_glWaitSync (0)
#define PARA_NUM_MIN_glShaderBinary (0)
#define PARA_NUM_MIN_glProgramBinary_special (0)
#define PARA_NUM_MIN_glDrawBuffers (0)
#define PARA_NUM_MIN_glDrawArrays_origin (0)
#define PARA_NUM_MIN_glDrawArraysInstanced_origin (0)
#define PARA_NUM_MIN_glDrawElementsInstanced_with_bound (0)
#define PARA_NUM_MIN_glDrawElements_with_bound (0)
#define PARA_NUM_MIN_glDrawRangeElements_with_bound (0)
#define PARA_NUM_MIN_glTestIntAsyn (0)
#define PARA_NUM_MIN_glPrintfAsyn (0)
#define PARA_NUM_MIN_glEGLImageTargetTexture2DOES (0)
#define PARA_NUM_MIN_glEGLImageTargetRenderbufferStorageOES (0)
#define PARA_NUM_MIN_glGenBuffers (0)
#define PARA_NUM_MIN_glGenRenderbuffers (0)
#define PARA_NUM_MIN_glGenTextures (0)
#define PARA_NUM_MIN_glGenSamplers (0)
#define PARA_NUM_MIN_glCreateProgram (0)
#define PARA_NUM_MIN_glCreateShader (0)
#define PARA_NUM_MIN_glFenceSync (0)
#define PARA_NUM_MIN_glCreateShaderProgramv (0)
#define PARA_NUM_MIN_glGenFramebuffers (0)
#define PARA_NUM_MIN_glGenProgramPipelines (0)
#define PARA_NUM_MIN_glGenTransformFeedbacks (0)
#define PARA_NUM_MIN_glGenVertexArrays (0)
#define PARA_NUM_MIN_glGenQueries (0)
#define PARA_NUM_MIN_glDeleteBuffers_origin (0)
#define PARA_NUM_MIN_glDeleteRenderbuffers (0)
#define PARA_NUM_MIN_glDeleteTextures (0)
#define PARA_NUM_MIN_glDeleteSamplers (0)
#define PARA_NUM_MIN_glDeleteProgram_origin (0)
#define PARA_NUM_MIN_glDeleteShader (0)
#define PARA_NUM_MIN_glDeleteSync (0)
#define PARA_NUM_MIN_glDeleteFramebuffers (0)
#define PARA_NUM_MIN_glDeleteProgramPipelines (0)
#define PARA_NUM_MIN_glDeleteTransformFeedbacks (0)
#define PARA_NUM_MIN_glDeleteVertexArrays_origin (0)
#define PARA_NUM_MIN_glDeleteQueries (0)
#define PARA_NUM_MIN_glLinkProgram_special (0)
#define PARA_NUM_MIN_glPixelStorei_origin (0)
#define PARA_NUM_MIN_glDisableVertexAttribArray_origin (0)
#define PARA_NUM_MIN_glEnableVertexAttribArray_origin (0)
#define PARA_NUM_MIN_glReadBuffer_special (0)
#define PARA_NUM_MIN_glVertexAttribDivisor_origin (0)
#define PARA_NUM_MIN_glShaderSource_special (0)
#define PARA_NUM_MIN_glVertexAttribIPointer_with_bound (0)
#define PARA_NUM_MIN_glVertexAttribIPointer_offset (0)
#define PARA_NUM_MIN_glBindVertexArray_special (0)
#define PARA_NUM_MIN_glBindBuffer_origin (0)
#define PARA_NUM_MIN_glBeginTransformFeedback (0)
#define PARA_NUM_MIN_glEndTransformFeedback (0)
#define PARA_NUM_MIN_glPauseTransformFeedback (0)
#define PARA_NUM_MIN_glResumeTransformFeedback (0)
#define PARA_NUM_MIN_glBindBufferRange (0)
#define PARA_NUM_MIN_glBindBufferBase (0)
#define PARA_NUM_MIN_glBindTexture (0)
#define PARA_NUM_MIN_glBindRenderbuffer (0)
#define PARA_NUM_MIN_glBindSampler (0)
#define PARA_NUM_MIN_glBindFramebuffer (0)
#define PARA_NUM_MIN_glBindProgramPipeline (0)
#define PARA_NUM_MIN_glBindTransformFeedback (0)
#define PARA_NUM_MIN_glActiveTexture (0)
#define PARA_NUM_MIN_glAttachShader (0)
#define PARA_NUM_MIN_glBlendColor (0)
#define PARA_NUM_MIN_glBlendEquation (0)
#define PARA_NUM_MIN_glBlendEquationSeparate (0)
#define PARA_NUM_MIN_glBlendFunc (0)
#define PARA_NUM_MIN_glBlendFuncSeparate (0)
#define PARA_NUM_MIN_glClear (0)
#define PARA_NUM_MIN_glClearColor (0)
#define PARA_NUM_MIN_glClearDepthf (0)
#define PARA_NUM_MIN_glClearStencil (0)
#define PARA_NUM_MIN_glColorMask (0)
#define PARA_NUM_MIN_glCompileShader (0)
#define PARA_NUM_MIN_glCullFace (0)
#define PARA_NUM_MIN_glDepthFunc (0)
#define PARA_NUM_MIN_glDepthMask (0)
#define PARA_NUM_MIN_glDepthRangef (0)
#define PARA_NUM_MIN_glDetachShader (0)
#define PARA_NUM_MIN_glDisable (0)
#define PARA_NUM_MIN_glEnable (0)
#define PARA_NUM_MIN_glFramebufferRenderbuffer (0)
#define PARA_NUM_MIN_glFramebufferTexture2D (0)
#define PARA_NUM_MIN_glFrontFace (0)
#define PARA_NUM_MIN_glGenerateMipmap (0)
#define PARA_NUM_MIN_glHint (0)
#define PARA_NUM_MIN_glLineWidth (0)
#define PARA_NUM_MIN_glPolygonOffset (0)
#define PARA_NUM_MIN_glReleaseShaderCompiler (0)
#define PARA_NUM_MIN_glRenderbufferStorage (0)
#define PARA_NUM_MIN_glSampleCoverage (0)
#define PARA_NUM_MIN_glScissor (0)
#define PARA_NUM_MIN_glStencilFunc (0)
#define PARA_NUM_MIN_glStencilFuncSeparate (0)
#define PARA_NUM_MIN_glStencilMask (0)
#define PARA_NUM_MIN_glStencilMaskSeparate (0)
#define PARA_NUM_MIN_glStencilOp (0)
#define PARA_NUM_MIN_glStencilOpSeparate (0)
#define PARA_NUM_MIN_glTexParameterf (0)
#define PARA_NUM_MIN_glTexParameteri (0)
#define PARA_NUM_MIN_glUniform1f (0)
#define PARA_NUM_MIN_glUniform1i (0)
#define PARA_NUM_MIN_glUniform2f (0)
#define PARA_NUM_MIN_glUniform2i (0)
#define PARA_NUM_MIN_glUniform3f (0)
#define PARA_NUM_MIN_glUniform3i (0)
#define PARA_NUM_MIN_glUniform4f (0)
#define PARA_NUM_MIN_glUniform4i (0)
#define PARA_NUM_MIN_glUseProgram (0)
#define PARA_NUM_MIN_glValidateProgram (0)
#define PARA_NUM_MIN_glVertexAttrib1f (0)
#define PARA_NUM_MIN_glVertexAttrib2f (0)
#define PARA_NUM_MIN_glVertexAttrib3f (0)
#define PARA_NUM_MIN_glVertexAttrib4f (0)
#define PARA_NUM_MIN_glBlitFramebuffer (0)
#define PARA_NUM_MIN_glRenderbufferStorageMultisample (0)
#define PARA_NUM_MIN_glFramebufferTextureLayer (0)
#define PARA_NUM_MIN_glVertexAttribI4i (0)
#define PARA_NUM_MIN_glVertexAttribI4ui (0)
#define PARA_NUM_MIN_glUniform1ui (0)
#define PARA_NUM_MIN_glUniform2ui (0)
#define PARA_NUM_MIN_glUniform3ui (0)
#define PARA_NUM_MIN_glUniform4ui (0)
#define PARA_NUM_MIN_glClearBufferfi (0)
#define PARA_NUM_MIN_glCopyBufferSubData (0)
#define PARA_NUM_MIN_glUniformBlockBinding (0)
#define PARA_NUM_MIN_glSamplerParameteri (0)
#define PARA_NUM_MIN_glSamplerParameterf (0)
#define PARA_NUM_MIN_glProgramParameteri (0)
#define PARA_NUM_MIN_glAlphaFuncxOES (0)
#define PARA_NUM_MIN_glClearColorxOES (0)
#define PARA_NUM_MIN_glClearDepthxOES (0)
#define PARA_NUM_MIN_glColor4xOES (0)
#define PARA_NUM_MIN_glDepthRangexOES (0)
#define PARA_NUM_MIN_glFogxOES (0)
#define PARA_NUM_MIN_glFrustumxOES (0)
#define PARA_NUM_MIN_glLightModelxOES (0)
#define PARA_NUM_MIN_glLightxOES (0)
#define PARA_NUM_MIN_glLineWidthxOES (0)
#define PARA_NUM_MIN_glMaterialxOES (0)
#define PARA_NUM_MIN_glMultiTexCoord4xOES (0)
#define PARA_NUM_MIN_glNormal3xOES (0)
#define PARA_NUM_MIN_glOrthoxOES (0)
#define PARA_NUM_MIN_glPointSizexOES (0)
#define PARA_NUM_MIN_glPolygonOffsetxOES (0)
#define PARA_NUM_MIN_glRotatexOES (0)
#define PARA_NUM_MIN_glScalexOES (0)
#define PARA_NUM_MIN_glTexEnvxOES (0)
#define PARA_NUM_MIN_glTranslatexOES (0)
#define PARA_NUM_MIN_glPointParameterxOES (0)
#define PARA_NUM_MIN_glSampleCoveragexOES (0)
#define PARA_NUM_MIN_glTexGenxOES (0)
#define PARA_NUM_MIN_glClearDepthfOES (0)
#define PARA_NUM_MIN_glDepthRangefOES (0)
#define PARA_NUM_MIN_glFrustumfOES (0)
#define PARA_NUM_MIN_glOrthofOES (0)
#define PARA_NUM_MIN_glRenderbufferStorageMultisampleEXT (0)
#define PARA_NUM_MIN_glUseProgramStages (0)
#define PARA_NUM_MIN_glActiveShaderProgram (0)
#define PARA_NUM_MIN_glProgramUniform1i (0)
#define PARA_NUM_MIN_glProgramUniform2i (0)
#define PARA_NUM_MIN_glProgramUniform3i (0)
#define PARA_NUM_MIN_glProgramUniform4i (0)
#define PARA_NUM_MIN_glProgramUniform1ui (0)
#define PARA_NUM_MIN_glProgramUniform2ui (0)
#define PARA_NUM_MIN_glProgramUniform3ui (0)
#define PARA_NUM_MIN_glProgramUniform4ui (0)
#define PARA_NUM_MIN_glProgramUniform1f (0)
#define PARA_NUM_MIN_glProgramUniform2f (0)
#define PARA_NUM_MIN_glProgramUniform3f (0)
#define PARA_NUM_MIN_glProgramUniform4f (0)
#define PARA_NUM_MIN_glTransformFeedbackVaryings (0)
#define PARA_NUM_MIN_glTexParameterfv (0)
#define PARA_NUM_MIN_glTexParameteriv (0)
#define PARA_NUM_MIN_glUniform1fv (0)
#define PARA_NUM_MIN_glUniform1iv (0)
#define PARA_NUM_MIN_glUniform2fv (0)
#define PARA_NUM_MIN_glUniform2iv (0)
#define PARA_NUM_MIN_glUniform3fv (0)
#define PARA_NUM_MIN_glUniform3iv (0)
#define PARA_NUM_MIN_glUniform4fv (0)
#define PARA_NUM_MIN_glUniform4iv (0)
#define PARA_NUM_MIN_glVertexAttrib1fv (0)
#define PARA_NUM_MIN_glVertexAttrib2fv (0)
#define PARA_NUM_MIN_glVertexAttrib3fv (0)
#define PARA_NUM_MIN_glVertexAttrib4fv (0)
#define PARA_NUM_MIN_glUniformMatrix2fv (0)
#define PARA_NUM_MIN_glUniformMatrix3fv (0)
#define PARA_NUM_MIN_glUniformMatrix4fv (0)
#define PARA_NUM_MIN_glUniformMatrix2x3fv (0)
#define PARA_NUM_MIN_glUniformMatrix3x2fv (0)
#define PARA_NUM_MIN_glUniformMatrix2x4fv (0)
#define PARA_NUM_MIN_glUniformMatrix4x2fv (0)
#define PARA_NUM_MIN_glUniformMatrix3x4fv (0)
#define PARA_NUM_MIN_glUniformMatrix4x3fv (0)
#define PARA_NUM_MIN_glVertexAttribI4iv (0)
#define PARA_NUM_MIN_glVertexAttribI4uiv (0)
#define PARA_NUM_MIN_glUniform1uiv (0)
#define PARA_NUM_MIN_glUniform2uiv (0)
#define PARA_NUM_MIN_glUniform3uiv (0)
#define PARA_NUM_MIN_glUniform4uiv (0)
#define PARA_NUM_MIN_glClearBufferiv (0)
#define PARA_NUM_MIN_glClearBufferuiv (0)
#define PARA_NUM_MIN_glClearBufferfv (0)
#define PARA_NUM_MIN_glSamplerParameteriv (0)
#define PARA_NUM_MIN_glSamplerParameterfv (0)
#define PARA_NUM_MIN_glInvalidateFramebuffer (0)
#define PARA_NUM_MIN_glInvalidateSubFramebuffer (0)
#define PARA_NUM_MIN_glClipPlanexOES (0)
#define PARA_NUM_MIN_glFogxvOES (0)
#define PARA_NUM_MIN_glLightModelxvOES (0)
#define PARA_NUM_MIN_glLightxvOES (0)
#define PARA_NUM_MIN_glLoadMatrixxOES (0)
#define PARA_NUM_MIN_glMaterialxvOES (0)
#define PARA_NUM_MIN_glMultMatrixxOES (0)
#define PARA_NUM_MIN_glPointParameterxvOES (0)
#define PARA_NUM_MIN_glTexEnvxvOES (0)
#define PARA_NUM_MIN_glClipPlanefOES (0)
#define PARA_NUM_MIN_glTexGenxvOES (0)
#define PARA_NUM_MIN_glProgramUniform1iv (0)
#define PARA_NUM_MIN_glProgramUniform2iv (0)
#define PARA_NUM_MIN_glProgramUniform3iv (0)
#define PARA_NUM_MIN_glProgramUniform4iv (0)
#define PARA_NUM_MIN_glProgramUniform1uiv (0)
#define PARA_NUM_MIN_glProgramUniform2uiv (0)
#define PARA_NUM_MIN_glProgramUniform3uiv (0)
#define PARA_NUM_MIN_glProgramUniform4uiv (0)
#define PARA_NUM_MIN_glProgramUniform1fv (0)
#define PARA_NUM_MIN_glProgramUniform2fv (0)
#define PARA_NUM_MIN_glProgramUniform3fv (0)
#define PARA_NUM_MIN_glProgramUniform4fv (0)
#define PARA_NUM_MIN_glProgramUniformMatrix2fv (0)
#define PARA_NUM_MIN_glProgramUniformMatrix3fv (0)
#define PARA_NUM_MIN_glProgramUniformMatrix4fv (0)
#define PARA_NUM_MIN_glProgramUniformMatrix2x3fv (0)
#define PARA_NUM_MIN_glProgramUniformMatrix3x2fv (0)
#define PARA_NUM_MIN_glProgramUniformMatrix2x4fv (0)
#define PARA_NUM_MIN_glProgramUniformMatrix4x2fv (0)
#define PARA_NUM_MIN_glProgramUniformMatrix3x4fv (0)
#define PARA_NUM_MIN_glProgramUniformMatrix4x3fv (0)
#define PARA_NUM_MIN_glBindAttribLocation (0)
#define PARA_NUM_MIN_glTexEnvf (0)
#define PARA_NUM_MIN_glTexEnvi (0)
#define PARA_NUM_MIN_glTexEnvx (0)
#define PARA_NUM_MIN_glTexParameterx (0)
#define PARA_NUM_MIN_glShadeModel (0)
#define PARA_NUM_MIN_glDrawTexiOES (0)
#define PARA_NUM_MIN_glVertexAttribIPointer_without_bound (0)
#define PARA_NUM_MIN_glVertexAttribPointer_without_bound (0)
#define PARA_NUM_MIN_glDrawElements_without_bound (0)
#define PARA_NUM_MIN_glDrawElementsInstanced_without_bound (0)
#define PARA_NUM_MIN_glDrawRangeElements_without_bound (0)
#define PARA_NUM_MIN_glFlushMappedBufferRange_special (0)
#define PARA_NUM_MIN_glBufferData_custom (0)
#define PARA_NUM_MIN_glBufferSubData_custom (0)
#define PARA_NUM_MIN_glCompressedTexImage2D_without_bound (0)
#define PARA_NUM_MIN_glCompressedTexSubImage2D_without_bound (0)
#define PARA_NUM_MIN_glCompressedTexImage3D_without_bound (0)
#define PARA_NUM_MIN_glCompressedTexSubImage3D_without_bound (0)
#define PARA_NUM_MIN_glTexImage2D_without_bound (0)
#define PARA_NUM_MIN_glTexImage3D_without_bound (0)
#define PARA_NUM_MIN_glTexSubImage2D_without_bound (0)
#define PARA_NUM_MIN_glTexSubImage3D_without_bound (0)
#define PARA_NUM_MIN_glPrintf (0)
#define PARA_NUM_MIN_glBindEGLImage (0)
#define PARA_NUM_MIN_glGraphicBufferData (0)
#define PARA_NUM_MIN_glReadGraphicBuffer (0)
#define PARA_NUM_MIN_glGetStaticValues (0)
#define PARA_NUM_MIN_glGetProgramDataSize (0)
#define PARA_NUM_MIN_glGetProgramData (0)
#define PARA_NUM_MIN_glSync (0)
#define PARA_NUM_MIN_glBindImageTexture (0)
#define PARA_NUM_MIN_glBindVertexBuffer (0)
#define PARA_NUM_MIN_glVertexAttribFormat (0)
#define PARA_NUM_MIN_glVertexAttribIFormat (0)
#define PARA_NUM_MIN_glVertexAttribBinding (0)
#define PARA_NUM_MIN_glDispatchCompute (0)
#define PARA_NUM_MIN_glDispatchComputeIndirect (0)
#define PARA_NUM_MIN_glMemoryBarrier (0)
#define PARA_NUM_MIN_glMemoryBarrierByRegion (0)
#define PARA_NUM_MIN_glFramebufferParameteri (0)
#define PARA_NUM_MIN_glSampleMaski (0)
#define PARA_NUM_MIN_glTexStorage2DMultisample (0)
#define PARA_NUM_MIN_glValidateProgramPipeline (0)
#define PARA_NUM_MIN_glVertexBindingDivisor (0)
#define PARA_NUM_MIN_glDrawArraysIndirect_with_bound (0)
#define PARA_NUM_MIN_glDrawArraysIndirect_without_bound (0)
#define PARA_NUM_MIN_glDrawElementsIndirect_with_bound (0)
#define PARA_NUM_MIN_glDrawElementsIndirect_without_bound (0)
#define PARA_NUM_MIN_glDiscardFramebufferEXT (0)
#define PARA_NUM_MIN_glTexBuffer (0)
#define PARA_NUM_MIN_glTexBufferRange (0)
#define PARA_NUM_MIN_glColorMaski (0)
#define PARA_NUM_MIN_glBlendFuncSeparatei (0)
#define PARA_NUM_MIN_glBlendEquationSeparatei (0)
#define PARA_NUM_MIN_glBindSharedGLImage (0)
#define PARA_NUM_MIN_glFramebufferSharedTexture2D (0)
#define PARA_NUM_MIN_glFramebufferEGLImage (0)
#endif  // IN_APP_TEST_GL_FUNCTION_ID_H

#ifndef COMPRESSION_H
#define COMPRESSION_H

#include <stdint.h>
#include <unistd.h>
#include <cstdint>

#define MAX_COMMON_PARA_LEN 4096
#define COMPRESS_GL_CALL_PARA_NUM(c)                                   \
    (c->para_type == ZERO_PARA ? 0                                     \
                               : ((c->para_type == SINGLE_PARA_8BIT || \
                                   c->para_type == SINGLE_PARA_16BIT)  \
                                      ? 1                              \
                                      : (1 + c->resource_para_num)))
#define COMPRESS_GL_CALL_COMMON_PARA_LEN(c)                       \
    (c->para_type == ZERO_PARA                                    \
         ? 0                                                      \
         : (c->para_type == SINGLE_PARA_8BIT                      \
                ? 1                                               \
                : (c->para_type == SINGLE_PARA_16BIT              \
                       ? 2                                        \
                       : (c->common_para_len ? c->common_para_len \
                                             : c->paras[0].para_size))))
#define COMPRESS_GL_CALL_COMMON_PARA_PTR(c)                                \
    ({                                                                     \
        char *_ptr =                                                       \
            (c->para_type == ZERO_PARA                                     \
                 ? nullptr                                                 \
                 : (c->para_type == SINGLE_PARA_8BIT                       \
                        ? (char *)&c->common_para_8bit                     \
                        : (c->para_type == SINGLE_PARA_16BIT               \
                               ? (char *)&c->common_para_16bit             \
                               : (c->common_para_len                       \
                                      ? ((char *)c->paras) +               \
                                            c->resource_para_num *         \
                                                sizeof(CompressParaElem)   \
                                      : (char *)c->paras[0].para_ptr))));  \
        if (c->para_type == MULTI_PARA && c->common_para_len == 0 &&       \
            c->resource_para_num > 1) {                                    \
            memcpy(c->paras, c->paras + sizeof(CompressParaElem),          \
                   (c->resource_para_num - 1) * sizeof(CompressParaElem)); \
        }                                                                  \
        _ptr;                                                              \
    })
#define COMPRESS_GL_CALL_SIZEOF(c)                                          \
    (c->para_type == ZERO_PARA                                              \
         ? 2                                                                \
         : (c->para_type == SINGLE_PARA_8BIT                                \
                ? 3                                                         \
                : (c->para_type == SINGLE_PARA_16BIT                        \
                       ? 4                                                  \
                       : (c->resource_para_num * sizeof(CompressParaElem) + \
                          c->common_para_len + 4))))
#define COMPRESS_GL_CALL_DATA_SIZE(c)                                       \
    ({                                                                      \
        int _d = 0;                                                         \
        for (int _i = 0;                                                    \
             c->para_type == MULTI_PARA && _i < c->resource_para_num; _i++) \
            _d += c->paras[_i].para_size;                                   \
        _d;                                                                 \
    })

#define COMPRESS_GL_CALL_FIRST_PARA_IS_SAME(origin_call, new_call)             \
    ({                                                                         \
        bool first_para_equal_flag = true;                                     \
        if (new_call->common_para_len != 0) {                                  \
            if (origin_call->common_para_len != new_call->common_para_len) {   \
                first_para_equal_flag = false;                                 \
            } else {                                                           \
                uint64_t *p = (uint64_t *)(&(                                  \
                    origin_call->paras[origin_call->resource_para_num]));      \
                uint64_t *q = (uint64_t *)(&(                                  \
                    new_call->paras[new_call->resource_para_num]));            \
                for (int i = 0; i < new_call->common_para_len / 8; i++) {      \
                    if (p[i] != q[i]) {                                        \
                        first_para_equal_flag = false;                         \
                        break;                                                 \
                    }                                                          \
                }                                                              \
                if (first_para_equal_flag) {                                   \
                    char *pc = (char *)(p + origin_call->common_para_len / 8); \
                    char *qc = (char *)(q + new_call->common_para_len / 8);    \
                    for (int i = 0; i < new_call->common_para_len % 8; i++) {  \
                        if (pc[i] != qc[i]) {                                  \
                            first_para_equal_flag = false;                     \
                            break;                                             \
                        }                                                      \
                    }                                                          \
                }                                                              \
            }                                                                  \
        }                                                                      \
        first_para_equal_flag;                                                 \
    })

enum CompressType {
    COMPRESS_TYPE_NONE = 0,
    COMPRESS_TYPE_NORMAL,
    COMPRESS_TYPE_DIFF
};

enum FrameCallType {
    FRAME_CALL_NORMAL = 0,
    FRAME_CALL_FLUSH,
    FRAME_CALL_END,
    FRAME_CALL_CONTEXT_LESS
};

typedef struct {
    uint64_t para_size;
    uint64_t para_ptr;
} ParaElem;

typedef struct {
    uint64_t call_id;
    uint64_t para_num;
    ParaElem paras[];
} GLCall;

typedef struct __attribute__((packed, aligned(4))) {
    int para_size;
    uint64_t para_ptr;
} CompressParaElem;

enum CallParaType {
    // No parameter
    ZERO_PARA = 0,
    // 8-bit parameter for handle ID
    SINGLE_PARA_8BIT,
    // 16-bit, max size of the second union of
    // CompressGLCall
    SINGLE_PARA_16BIT,
    // Multiple parameters
    MULTI_PARA,
};

enum VertexCompressMode {
    VERTEX_LRU_HIT = 0,
    VERTEX_ENTROPY,
    VERTEX_QUANTIZATION_ENTROPY,
    VERTEX_XOR_ENTROPY,
};

typedef struct __attribute__((packed, aligned(4))) {
    unsigned int compressed : 1;
    unsigned int raw_len : 31;
} TextureHead;

typedef struct __attribute__((packed, aligned(4))) {
    unsigned int compress_mode: 2;
    unsigned int buffer_id : 30;
} VertexHead;

typedef union __attribute__((packed, aligned(4))) {
    TextureHead texture_head;
    VertexHead vertex_head;
} CompressHead;

typedef struct __attribute__((packed, aligned(2))) {
    union {
        struct {
            // CallParaType
            unsigned short para_type : 2;
            // Max ID is 16383
            unsigned short call_id : 14;
        };
    };
    union {
        // Used to store simple parameters directly, such as various handles
        char common_para_8bit;
        unsigned short common_para_16bit;
        struct {
            // Number of resource parameters, up to 16, excluding the first
            // non-resource parameter
            unsigned short resource_para_num : 4;
            // The length of the common parameters, up to 4096 bits
            unsigned short common_para_len : 12;
        };
    };
    // Resource parameters' sizes and pointers
    CompressParaElem paras[];
    // Non-resource parameters, i.e., the first parameter
} CompressGLCall;

typedef struct __attribute__((packed, aligned(4))) {
    // Up to 8 compress types
    unsigned int compress_type : 4;

    // Maximum payload size is 256MB
    unsigned int payload_len : 28;

    unsigned int frame_call_type : 16;

    // Data size after decompression
    uint32_t actual_data_len;

    // Number of GL calls after decompression
    unsigned int actual_gl_num : 16;
    uint64_t frame_time;
#ifdef ENABLE_CHECKSUM
    uint64_t checksum;
#endif
} DataPacketHeader;

#endif  // COMPRESSION_H

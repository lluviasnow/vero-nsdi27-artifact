//
// Created by linli on 2/1/2023.
//

#ifndef IN_APP_TEST_NETWORK_H
#define IN_APP_TEST_NETWORK_H

#include <stdint.h>
#include <unistd.h>

#define BUF_SIZE 4096

enum ControlMSG {
    MSG_CREATE_THREAD = 0,
    MSG_MAIN_CLIENT_CONNECT,
    MSG_CREATE_MEM_MAPPER,
    MSG_SERVER_STOP,
};

typedef struct ControlPacket {
    uint64_t thread_id;
    ControlMSG msg;
    int extra_data;
} ControlPacket;

typedef struct __attribute__((packed, aligned(4))) {
    uint64_t mem_addr;
    uint32_t size;
} RemoteMemHeader;

#endif  // IN_APP_TEST_NETWORK_H

//
// Created by yoda on 2023/9/14.
//

#ifndef CLIENT_APP_IAPPSERVICE_H
#define CLIENT_APP_IAPPSERVICE_H

#include <sstream>
#include <string>
#include <vector>

namespace android {

class AppInfo {
   public:
    std::string name;
    std::string package;
    std::vector<uint8_t> icon;

    void serialize(std::ostringstream &oss) {
        // Serialize name
        uint32_t name_size = name.size();
        oss.write((const char *)(&name_size), sizeof(name_size));
        oss.write(name.c_str(), name_size);

        // Serialize package
        uint32_t package_size = package.size();
        oss.write((const char *)(&package_size), sizeof(package_size));
        oss.write(package.c_str(), package_size);

        // Serialize icon
        uint32_t icon_size = icon.size();
        oss.write((const char *)(&icon_size), sizeof(icon_size));
        oss.write((const char *)(icon.data()), icon_size);
    }
};

class AppInfoList {
   public:
    std::vector<AppInfo> list;

    void serialize(std::ostringstream &oss) {
        uint32_t list_size = list.size();
        oss.write((const char *)(&list_size), sizeof(list_size));
        for (auto &app_info : list) {
            app_info.serialize(oss);
        }
    }
};

typedef struct __attribute__((packed, aligned(2))) {
    short opcode;
    short data_len;
} AppEvent;

enum class AppEventOpcode {
    APP_EVENT_GET_ALL_APP_INFO = 0,
    APP_EVENT_START_APP,
    APP_EVENT_STOP_APP,
};

class IAppService {
   public:
    virtual ~IAppService() = default;

    // App control
    virtual void get_all_app_info() = 0;
    virtual void start_app(std::string package_name) = 0;
    virtual void stop_app(std::string package_name) = 0;
};

}  // namespace android

#endif  // CLIENT_APP_IAPPSERVICE_H

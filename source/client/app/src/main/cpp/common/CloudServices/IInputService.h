#ifndef IAPPSERVICE_H
#define IAPPSERVICE_H

#include <boost/archive/text_iarchive.hpp>
#include <boost/archive/text_oarchive.hpp>
#include <vector>

namespace android {

typedef struct __attribute__((packed, aligned(2))) {
     short action;
     short x;
     short y;
} CloudInputEvent;

class IInputService {
   public:
    virtual ~IInputService() = default;

    // Input control
    virtual void inject_touch_events(short action, short x, short y) = 0;
};

}  // namespace android

#endif  // IAPPSERVICE_H
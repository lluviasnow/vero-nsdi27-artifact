# Android video receiver and capture server

The receiver displays H.264 video from the paired Android capture server and
returns touch input. Install `client/vero-video-debug.apk`
and follow the [deployment and build guide](../../docs/ANDROID_VIDEO.md).

This implementation derives from [ScrcpyForAndroid](https://github.com/zwc456baby/ScrcpyForAndroid)
and retains its [GPLv3 license](LICENSE). It uses its own paired protocol;
the official scrcpy server is a separate implementation.

The receiver reads an eight-byte resolution header and complete input-event
packets. Audio is disabled. Video requests 120 FPS and
supports a 2160 x 1080 setting and 90/45/18 Mbps targets. Decoder output logs
count buffers released to the Surface.

Use the dedicated video container and the ADB tunnel in the deployment guide.
Keep the server's ADB port bound to loopback. Record the server renderer,
MediaCodec encoder and stream dimensions with each measurement.

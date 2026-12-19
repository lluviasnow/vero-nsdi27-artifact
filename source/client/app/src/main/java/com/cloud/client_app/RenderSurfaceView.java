package com.cloud.client_app;

import android.content.Context;
import android.os.Build;
import android.util.AttributeSet;
import android.util.Log;
import android.view.MotionEvent;
import android.view.Surface;
import android.view.SurfaceView;
import android.view.SurfaceHolder;
import android.view.View;
import android.widget.LinearLayout;

import androidx.annotation.NonNull;

public class RenderSurfaceView extends SurfaceView implements SurfaceHolder.Callback, View.OnTouchListener {
    private float lastX = (float) -1.0;
    private float lastY = (float) -1.0;
    private float initX = (float) -1.0;
    private float initY = (float) -1.0;
    private long lastTouchTime = -1;
    private final long touchTimeThreshold = 100; // ms
    private final float touchDistanceThreshold = 81; // px^2
    private final float widthRatio = 16.0f;
    private final float heightRatio = 9.0f;
    // The pinned Vero Android container reports 1080 x 2160 in `wm size`.
    // Touch coordinates must use that display size, even though the client
    // render surface is laid out at 9:16.
    private final int serverShortSide = 1080;
    private final int serverLongSide = 2160;
    int rotation = 0;

    public RenderSurfaceView(Context context) {
        super(context);
        init();
    }

    public RenderSurfaceView(Context context, AttributeSet attrs) {
        super(context, attrs);
        init();
    }

    public RenderSurfaceView(Context context, AttributeSet attrs, int defStyleAttr) {
        super(context, attrs, defStyleAttr);
        init();
    }

    void init() {
        this.setOnTouchListener(this);
        getHolder().addCallback(this);
    }

    @Override
    public void surfaceCreated(@NonNull SurfaceHolder holder) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            holder.getSurface().setFrameRate(MainActivity.MAX_REFRESH_RATE, Surface.FRAME_RATE_COMPATIBILITY_DEFAULT);
        }

        // Keep the 9:16 render surface inside the space left above the controls.
        // Using only getWidth() made a portrait surface taller than the weighted
        // layout slot and pushed the address field and Connect button offscreen.
        int width = (int) (Math.min(getWidth(), getHeight() * heightRatio / widthRatio) / heightRatio)
                * (int) heightRatio;
        if (width <= 0) {
            return;
        }
        LinearLayout.LayoutParams layoutParams = new LinearLayout.LayoutParams(
                width, (int) (width / heightRatio * widthRatio));
        setLayoutParams(layoutParams);
    }

    @Override
    public void surfaceChanged(@NonNull SurfaceHolder holder, int format, int width, int height) {
        // do nothing
    }

    @Override
    public void surfaceDestroyed(@NonNull SurfaceHolder holder) {
        // do nothing
    }

    @Override
    public boolean onTouch(View v, MotionEvent event) {
        if (v != this)
            return false;

        int count = event.getPointerCount();
        int action = event.getActionMasked();
        float x = event.getX();
        float y = event.getY();

        switch (action) {
            case MotionEvent.ACTION_DOWN:
                if (count == 1) {
                    initX = lastX = x;
                    initY = lastY = y;
                    lastTouchTime = System.currentTimeMillis();
                    onTouchEvent(MotionEvent.ACTION_DOWN, x, y);
                }
                break;
            case MotionEvent.ACTION_MOVE:
                if (count == 1) {
                    onTouchEvent(MotionEvent.ACTION_MOVE, x, y);
                    lastX = x;
                    lastY = y;
                }
                break;
            case MotionEvent.ACTION_UP:
                if (count == 1) {
                    long duration = System.currentTimeMillis() - lastTouchTime;
                    float distance = (x - initX) * (x - initX) + (y - initY) * (y - initY);
                    onTouchEvent(MotionEvent.ACTION_UP, x, y);
                    lastX = -1;
                    lastY = -1;
                }
                break;
        }
        return true;
    }

    @Override
    public boolean performClick() {
        super.performClick();
        return true;
    }

    public void setRotation(int rotation) {
        this.rotation = rotation;
        setNativeRotation(rotation);
    }

    private void onTouchEvent(int action, float x, float y) {
        if (getWidth() <= 0 || getHeight() <= 0) {
            return;
        }
        x = x / getWidth() * serverShortSide;
        y = y / getHeight() * serverLongSide;
        if (rotation == 1) {
            float temp = x;
            x = y;
            y = serverShortSide - temp;
        }
        injectTouchEvent(action, x, y);
    }

    public native void injectTouchEvent(int action, float x, float y);
    public native void setNativeRotation(int rotation);
}

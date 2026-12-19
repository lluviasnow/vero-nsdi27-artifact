package com.cloud.client_app;

import androidx.appcompat.app.AppCompatActivity;

import android.content.SharedPreferences;
import android.os.Bundle;
import android.util.Log;
import android.view.KeyEvent;
import android.view.Surface;
import android.view.View;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.widget.TextView;

import com.cloud.client_app.databinding.ActivityMainBinding;

import java.util.Objects;

public class MainActivity extends AppCompatActivity {
    static {
        System.loadLibrary("glclient");
    }

    public static final float MAX_REFRESH_RATE = 120;
    private ActivityMainBinding binding;
    private boolean connectionStatus = false;
    private SharedPreferences.Editor ipCacheEditor;
    private SharedPreferences.Editor rotationCacheEditor;
    private static final String IP_MATCHER = "^((25[0-5]|2[0-4]\\d|[01]?\\d\\d?)\\.){3}(25[0-5]|2[0-4]\\d|[01]?\\d\\d?):\\d*$";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        binding = ActivityMainBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());
        SharedPreferences ipCache = this.getApplicationContext().getSharedPreferences("IP", 0);
        ipCacheEditor = ipCache.edit();

        binding.buttonConnect.setOnClickListener(this::onConnectClick);
        binding.buttonConnect.setBackgroundColor(0xFF6200EE);

        // 兼容自动化：设置软键盘回车键监听逻辑
        binding.ipEditText.setOnEditorActionListener((TextView v, int actionId, KeyEvent event) -> {
            if (actionId == EditorInfo.IME_ACTION_DONE ||
                    (event != null && event.getAction() == KeyEvent.ACTION_DOWN && event.getKeyCode() == KeyEvent.KEYCODE_ENTER)) {
                onConnectClick(binding.buttonConnect);
                return true;
            }
            return false;
        });

        String ipCacheText = ipCache.getString("IP", "");
        // Examine whether a string is a valid IP address
        binding.ipEditText.setText(ipCacheText);

        // ★ 兼容自动化：App启动时强制让输入框获取焦点，光标直接进入
        // 这样自动化脚本就不需要去找它的各种坐标或者猜位置了，直接无脑发文本即可
        binding.ipEditText.post(() -> {
            binding.ipEditText.requestFocus();
            binding.ipEditText.setSelection(binding.ipEditText.getText() == null ? 0 : binding.ipEditText.getText().length());
        });

        binding.switchRotation.setOnCheckedChangeListener(this::onSwitchChange);
        SharedPreferences rotationCache = this.getApplicationContext().getSharedPreferences("Rotation", 0);
        rotationCacheEditor = rotationCache.edit();
        boolean rotation = rotationCache.getBoolean("Rotation", false);
        binding.switchRotation.setChecked(rotation);
    }

    public void onConnectClick(View view) {
        if (connectionStatus) {
            binding.buttonConnect.setText(R.string.connect_button_text);
            binding.buttonConnect.setBackgroundColor(0xFF6200EE);
            connectionStatus = false;
            stop();
        } else {
            int compositorHz = Math.max(1, Math.min((int) MAX_REFRESH_RATE,
                    Math.round(getWindowManager().getDefaultDisplay().getRefreshRate())));
            Log.i("VeroClient", "Requested compositor refresh rate: " + compositorHz + " Hz");
            run(binding.surfaceViewCloud.getHolder().getSurface(),
                    Objects.requireNonNull(binding.ipEditText.getText()).toString(), compositorHz);
        }
    }

    public void onSwitchChange(View view, boolean isChecked) {
        binding.surfaceViewCloud.setRotation(isChecked ? 1 : 0);
        rotationCacheEditor.putBoolean("Rotation", isChecked);
        rotationCacheEditor.apply();
    }

    public void onServerStatusChange(boolean serverStatus) {
        // if the server connection is lost, disconnect the client
        if (!serverStatus) {
            runOnUiThread(() -> {
                binding.buttonConnect.setText(R.string.connect_button_text);
                binding.buttonConnect.setBackgroundColor(0xFF6200EE);
                connectionStatus = false;
                stop();
            });
        }
        // if the server connection is established while the client UI and connection status haven't been updated,
        // update the UI and status
        if (serverStatus && !connectionStatus) {
            runOnUiThread(() -> {
                binding.buttonConnect.setText(R.string.disconnect_button_text);
                binding.buttonConnect.setBackgroundColor(0xFFFF6347);
                ipCacheEditor.putString("IP", binding.ipEditText.getText().toString());
                ipCacheEditor.apply();
                connectionStatus = true;
            });
        }
    }

    public native void run(Surface surface, String ip, int compositorHz);

    public native void stop();
}

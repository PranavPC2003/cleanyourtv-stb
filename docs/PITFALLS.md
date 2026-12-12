# Troubleshooting & Pitfalls Manual

Quick fixes for every real issue observed during Jio STB & Airtel Xstream customization:

---

## 1. "Security Error / Can't Connect" in Hotstar, YouTube, or F1 TV
* **Cause:** STB hardware clock drifted back to 1970 (or out of sync), failing HTTPS certificate verification.
* **Fix:**
  ```powershell
  $epoch = [int64](Get-Date -UFormat %s) * 1000
  adb -s <STB_IP>:5555 shell "cmd alarm set-timezone Asia/Kolkata; cmd alarm set-time $epoch"
  ```

## 2. Apps Spin Infinitely / "No Internet" Despite Wi-Fi Connected
* **Cause:** `private_dns_mode` set to `hostname` (e.g. `dns.adguard-dns.com`) fails if port `853` DoT is blocked/slow on your ISP route.
* **Fix:**
  ```powershell
  adb -s <STB_IP>:5555 shell settings put global private_dns_mode off
  adb -s <STB_IP>:5555 shell settings put global captive_portal_mode 0
  ```

## 3. JioTV+ Crashes Immediately on Launch
* **Symptom:** `ActivityNotFoundException: No Activity found to handle Intent { dat=app://open.sso.app }`
* **Cause:** `com.media.jio.sso.stb` was disabled.
* **Fix:**
  ```powershell
  adb -s <STB_IP>:5555 shell pm enable com.media.jio.sso.stb
  adb -s <STB_IP>:5555 shell pm enable com.netflix.partnertoken
  ```

## 4. Stock Jio Launcher Re-appears After Reboot
* **Cause:** On `JHSC200` (Android 11), `pm disable-user` alone is not always sticky across cold boots.
* **Fix:** Combine `pm suspend` + `pm disable-user` + `set-home-activity`:
  ```powershell
  adb -s <STB_IP>:5555 shell pm suspend --user 0 com.iwedia.ui.rjio.launcher.reliance
  adb -s <STB_IP>:5555 shell pm disable-user --user 0 com.iwedia.ui.rjio.launcher.reliance
  adb -s <STB_IP>:5555 shell cmd package set-home-activity com.gathin.tvhome/.MainActivity
  ```

## 5. `INSTALL_FAILED_NO_MATCHING_ABIS` When Sideloading APKs
* **Cause:** Jio `JHSC200` / `JMSC200` run **32-bit `armeabi-v7a`** userspace.
* **Fix:** Always pick `armeabi-v7a` (or universal) builds for APKs like Stremio / F1 TV.

## 6. ADB Says `error: more than one device/emulator`
* **Cause:** An Android phone is plugged into the laptop for USB tethering.
* **Fix:** Always pass `-s <STB_IP>:5555` (never run bare `adb`).

## 7. Display & HDMI-CEC Optimizations
* **1:1 Pixel Mapping:** Disable Jio's 99% underscan (`display_overscan` → 100%) in TV Settings.
* **Deep Color:** Switch `RGB 8bit` → `YCbCr422 12bit` in Display Settings to prevent dark-scene banding on 4K TVs.
* **HDMI-CEC Sync:**
  ```powershell
  adb -s <STB_IP>:5555 shell settings put global hdmi_control_enabled 1
  adb -s <STB_IP>:5555 shell settings put global hdmi_control_one_touch_play_enabled 1
  adb -s <STB_IP>:5555 shell settings put global hdmi_control_auto_device_off_enabled 1
  ```

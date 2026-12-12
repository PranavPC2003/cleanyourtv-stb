# Agent Guardrails (`AGENTS.md`)

Follow these strict rules whenever modifying any Android/Google TV Set-Top Box (Jio, Airtel, Skyworth, Technicolor, or generic ISP STB) on behalf of the user:

## 1. Device Isolation (`-s` Always)
- Users often tether internet via a USB-connected Android phone while working on the STB over Wi-Fi/Ethernet.
- **NEVER** run bare `adb shell`, `adb install`, or `adb push`. Always pass `-s <STB_IP>:5555` (or verify `$env:ANDROID_SERIAL`).

## 2. Reversible Changes Only
- Use `pm disable-user --user 0 <pkg>` instead of `pm uninstall` for vendor bloat so a 1-line restore works cleanly.
- **Exception for Jio Stock Launcher Reboot Loops:** On JioOS (`JHSC200` / Android 11), `pm disable-user` alone can be bypassed or re-enabled on reboot. Use:
  ```sh
  adb -s <STB_IP>:5555 shell pm suspend --user 0 com.iwedia.ui.rjio.launcher.reliance
  adb -s <STB_IP>:5555 shell pm disable-user --user 0 com.iwedia.ui.rjio.launcher.reliance
  adb -s <STB_IP>:5555 shell cmd package set-home-activity com.gathin.tvhome/.MainActivity
  ```

## 3. Mandatory Keep-List (Never Disable)
Never disable these on Jio STB — disabling them breaks live TV, SSO logins, or the physical remote:
- `com.media.jio.sso.stb` (Jio SSO — disabling crashes JioTV+ with `app://open.sso.app`)
- `com.netflix.partnertoken`
- `com.jio.media.jiotvplus` / `com.jio.stb.catv` (Live TV & EPG)
- `com.jio.remote.btserver`, `com.jio.universalsetup`, `com.rjil.jio.stb.commandreceiver` (Bluetooth remote, IR TV power/volume)
- Core Android TV packages (`com.android.tv.settings`, `android`, `com.android.systemui`, `com.android.providers.*` media/settings)

## 4. Network & TLS Gotchas
- **APIPA fails CWMP:** Direct Ethernet without a DHCP server assigns `169.254.x.x`. Android refuses to start TR-069 CWMP jobs on link-local interfaces. Always serve `192.168.50.0/24` (or another RFC1918 subnet).
- **1970 RTC Bug:** Cold-booted STBs have no battery-backed RTC. Serve NTP (`UDP:123` + DHCP Option 42) during provisioning, and sync time via `cmd alarm set-time` after ADB opens — otherwise Hotstar/YouTube/F1 TV throw SSL/Security errors.
- **Never intercept `api.jio.com`** in DNS spoofing, and do **not** leave unreachable Private DNS (`dns.adguard-dns.com` on blocked DoT port 853) enabled if apps spin infinitely (`settings put global private_dns_mode off`).

## 5. Architecture & Sideloading
- Jio JHSC200 / JMSC200 run **32-bit `armeabi-v7a` userspace** even on 64-bit-capable Amlogic SoCs. Always verify `ro.product.cpu.abilist` before sideloading APKs via `adb install`.
- Do not commit personal Wi-Fi SSIDs, MAC addresses, RSN serials, or emails into git.

# AI Agent Bootstrap Prompt (`PROMPT.md`)

Paste this prompt into Antigravity, Gemini CLI, Codex, or Claude Code from inside the cloned `cleanyourtv-stb` repository:

---

```text
Read AGENTS.md, README.md, and docs/WHY_IT_WAS_HARD.md in this repo first.

Goal: Safely unlock ADB (if locked on any Android/Google TV Set-Top Box), debloat carrier ad/telemetry packages, install and customize CleanYourTV (Spotlight dock + per-app backdrops + remote key remapping), and verify with real TV screenshots via `adb screencap`.

Before touching anything, inspect my local machine and ask me ONLY the minimum missing questions:
1. Check OS, Python 3, Docker, JDK 17-22, Android SDK / `adb`, and currently attached `adb devices -l` (check if a phone is plugged in via USB tethering — if so, NEVER run bare `adb` without `-s <STB_TARGET>`).
2. Ask me:
   - STB brand/operator & model (e.g., Jio `JHSC200v3`/`JMSC200A`, Airtel Xstream, Skyworth, SEI Robotics, or generic Android TV box)
   - Network setup (Same home Wi-Fi/router, OR direct Laptop ↔ STB Ethernet cable)
   - Which apps and physical remote shortcuts I want on my home screen

Then guide me step by step:
- If **ADB is already reachable over Wi-Fi** (`<tv_ip>:5555`): verify CPU ABI (`armeabi-v7a` vs `arm64-v8a`), back up `pm list packages`, apply a safe user-space debloat list (`pm disable-user`), build/install CleanYourTV, push `config.json`, remap remote keys, and verify with `screencap`.
- If **STB has ADB stripped/locked behind TR-069** (like Jio STBs):
  - Check whether USB/Router DNS path works OR if we should use the **Direct Laptop ↔ STB Ethernet mini-ISP setup** (`scripts/jio/`).
  - Check Windows ICS (`SharedAccess`) and firewall ports (`53, 67, 123, 7547, 8443, 9443`), configure a real `192.168.50.0/24` subnet (NEVER APIPA `169.254.x.x`), serve DHCP + Option 42 NTP (fixes 1970 RTC OpenSSL error), DNS spoof (`acs.oss.jio.com` only, NEVER `api.jio.com`), and forged TLS chain -> GenieACS to enable ADB.
  - Tell me clearly whenever you need me to plug a cable, power-cycle the STB 12V adapter, or accept "Allow USB debugging?" on the TV screen.
- If **STB has greyed-out ADB** (like Airtel Xstream / Technicolor):
  - Walk me through `docs/AIRTEL_XSTREAM.md` (`EnableGreyedADB` provider bypass), dump packages first, then run a safe debloat + launcher handover.

Never guess device state. Verify every milestone (ADB state, launcher takeover across reboot, live TV apps opening, and screenshots) before moving on.
```

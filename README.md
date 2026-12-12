# CleanYourTV STB (`cleanyourtv-stb`)

Turn **any carrier-locked, ad-heavy Android Set-Top Box (STB)** into a fast, zero-ad **Spotlight Home** using [`Gathin23/cleanyourtv`](https://github.com/Gathin23/cleanyourtv) — **no root, reversible in one command**, and structured so **any AI coding assistant** (Antigravity, Gemini CLI, Claude Code, Codex) can inspect your PC and guide you to a clean TV.

Tested on one of the toughest locked operator boxes (**Reliance Jio `JHSC200v3`**, stripped Developer Options + TR-069 lock), with adaptable workflows for **Airtel Xstream (Technicolor)** and **any global ISP/operator STB** (Skyworth, SEI Robotics, Sagemcom, generic Amlogic/Realtek boxes). If it works on a hard-locked box with no Developer Options and no USB trick, simpler STBs are effortless.

---

## Real-TV Screenshots (`JHSC200v3` · Android TV 11)

| Row 1 · Spotlight Home | Row 1 · Stremio Orbit Backdrop | Row 1 · Netflix Floral Scrim |
| :---: | :---: | :---: |
| ![Home Spotlight](docs/screenshots/01-home-row1-jiotv.png) | ![Stremio Spotlight](docs/screenshots/02-home-row1-stremio.png) | ![Netflix Spotlight](docs/screenshots/03-home-row1-netflix.png) |
| **Row 2 · Frosted Dock Shifts Down** | **Row 2 · F1 TV Night Backdrop** | **Row 2 · SonyLIV Stadium Backdrop** |
| ![Row 2 Spotlight](docs/screenshots/04-spotlight-row2-youtube.png) | ![F1 TV Backdrop](docs/screenshots/05-f1tv-backdrop.png) | ![SonyLIV Backdrop](docs/screenshots/06-sonyliv-backdrop.png) |

---

## Why Locked STBs Aren't Plug-and-Play Like Normal Android TVs

Standard `CleanYourTV` assumes: *tap Build 7× → enable Network ADB → run script over Wi-Fi*. Carrier STBs lock down every step:

| Hurdle | Hard-Locked Operator STBs (e.g., Jio `JHSC200`) | Policy-Locked STBs (e.g., Airtel Xstream / Technicolor) | Standard / Partially Unlocked STBs |
| :--- | :--- | :--- | :--- |
| **ADB Access** | Stripped from UI; `adbd` only starts via **TR-069 (CWMP)** provisioning (`acs.oss.jio.com`). | Toggle is **greyed out / locked** in Settings. | Standard Developer Options / Network ADB. |
| **Why Guides Fail** | USB pendrive/`Eject USB` trick missing on newer builds; fiber routers block DNS/DHCP hijacking. | Sideloading & accessibility switches hidden or restricted. | Stock launcher fights back on reboot. |
| **Working Unlock** | **Direct Laptop ↔ STB Ethernet mini-ISP**: DHCP (`192.168.50.0/24`) + Option 42 NTP + DNS spoof + forged TLS proxy + GenieACS. | Provider/accessibility bypass (`naviyanka/EnableGreyedADB`). | Direct `adb connect <STB_IP>:5555`. |
| **Post-Unlock Fix** | **`pm suspend` + `pm disable-user`**, keep SSO/BT/Live TV packages, fix 1970 RTC clock drift. | `pm disable-user`, keep DVB/tuner & RCU services. | `pm disable-user` + `set-home-activity`. |

👉 Full breakdown of every dead end (APIPA `169.254.x.x`, 1970 clock OpenSSL rejection, Windows ICS port locks, reboot loops) in [**`docs/WHY_IT_WAS_HARD.md`**](docs/WHY_IT_WAS_HARD.md).

---

## Use With an AI Coding Assistant (Recommended)

Clone this repo and open it in **Antigravity**, **Gemini CLI**, **Codex**, or **Claude Code**, then paste [**`PROMPT.md`**](PROMPT.md):

```bash
git clone https://github.com/PranavPC2003/cleanyourtv-stb.git
cd cleanyourtv-stb
```

Your assistant reads [`AGENTS.md`](AGENTS.md) and [`PROMPT.md`](PROMPT.md), inspects your OS/network adapters/ADB state, tells you exact cable & power-cycle steps, unlocks ADB, debloats safely, and verifies everything with `adb screencap`.

> **Agent Benchmark Note (Antigravity vs. Claude Code):** When handed the initial hard-locked STB context, Claude Code dismissed the TR-069 / eMudhra ACS unlock path as impractical. **Antigravity** executed end-to-end autonomously — building the local DHCP+NTP+DNS+forged-TLS stack over direct Ethernet, unlocking wireless ADB through 2037, patching the Java Spotlight launcher, and visually verifying every screen via `adb screencap`.

---

## What Gets Customized

1. **ADB Unlock Without Root:** TR-069 local ACS provisioning (`scripts/jio/`) or greyed-ADB bypass (`docs/AIRTEL_XSTREAM.md`), or straight Wi-Fi ADB on open boxes.
2. **Safe Reversible Debloat (`pm disable-user`):** Strips ad engines, telemetry, OTA nags, and aggressive task killers while keeping Live TV, SSO logins, Bluetooth remote, and IR volume/power intact.
3. **Spotlight Dock & 1080p WebP Backdrops ([`spotlight-dock-backdrops.patch`](launcher/patches/spotlight-dock-backdrops.patch)):**
   - Frosted dock shifts smoothly to Row 2 when pressing Down (Row 1 slides up & fades).
   - Per-app 1080p WebP backdrops decoded directly as `RGB_565` in `LruCache` (~12–18 ms, smooth on 2 GB STBs).
4. **Hardware Remote Mapping & Display Calibration:** Custom `app_keys`, 100% 1:1 pixel mapping (no overscan blur), `YCbCr422` 12-bit color, and HDMI-CEC sync.

---

## Safety & 1-Command Restore

- Never `pm uninstall` core/vendor packages — everything uses reversible `pm disable-user --user 0` (plus `pm suspend` on sticky stock launchers).
- **Restore stock anytime:** [`scripts/jio/restore.ps1`](scripts/jio/restore.ps1)
- Disable wireless ADB when finished tinkering if you want the box locked down again (`adb -s <STB_IP>:5555 shell settings put global adb_enabled 0`).

---

## Credits

- Built on [`Gathin23/cleanyourtv`](https://github.com/Gathin23/cleanyourtv)
- Jio TR-069 provisioning research inspired by [`sideload-jiostb`](https://github.com/vishalbeniwal/sideload-jiostb)
- Greyed-ADB provider technique: [`naviyanka/EnableGreyedADB`](https://github.com/naviyanka/EnableGreyedADB)

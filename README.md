# Clean Indian STB (`CleanYourTV` for Jio STB & Airtel Xstream)

Turn ad-heavy, carrier-locked Indian Set-Top Boxes (**Reliance Jio STB** & **Airtel Xstream**) into a fast, zero-ad **Spotlight Home** using [`Gathin23/cleanyourtv`](https://github.com/Gathin23/cleanyourtv) — **no root, reversible in one command**, and structured so **any AI coding assistant** (Claude Code, Gemini CLI, Codex, Antigravity) can inspect your PC and walk you step-by-step to the finish line.

---

## Real-TV Screenshots (`JHSC200v3` · Android TV 11)

| Row 1 · Spotlight JioTV+ | Row 1 · Stremio Orbit Backdrop | Row 1 · Netflix Floral Scrim |
| :---: | :---: | :---: |
| ![JioTV+ Spotlight](docs/screenshots/01-home-row1-jiotv.png) | ![Stremio Spotlight](docs/screenshots/02-home-row1-stremio.png) | ![Netflix Spotlight](docs/screenshots/03-home-row1-netflix.png) |
| **Row 2 · Frosted Dock Shifts Down** | **Row 2 · F1 TV Night Backdrop** | **Row 2 · SonyLIV Stadium Backdrop** |
| ![Row 2 Spotlight](docs/screenshots/04-spotlight-row2-youtube.png) | ![F1 TV Backdrop](docs/screenshots/05-f1tv-backdrop.png) | ![SonyLIV Backdrop](docs/screenshots/06-sonyliv-backdrop.png) |

---

## Why This Isn't Straightforward Like Normal Android TVs

On a retail Sony/TCL/Mi TV, `CleanYourTV` takes ~15 minutes: tap *Build* 7 times → enable Network ADB → run `disable.sh`.  
On Indian ISP STBs, **all of those doors are locked**:

| Hurdle | Reliance Jio STB (`JHSC200` / `JMSC200`) | Airtel Xstream Box (Technicolor) |
| :--- | :--- | :--- |
| **Developer Options / ADB** | Stripped from UI; `adbd` only opens via carrier **TR-069 (CWMP)** provisioning (`acs.oss.jio.com`). | Toggle is **greyed out / locked** in stock Settings. |
| **USB Pendrive / Router Trick** | Community guide uses *My Music → Eject USB → hidden Settings*. Fails if no pendrive, MTP fails, or `Eject USB` is missing. Router DHCP/DNS lock or unpluggable fiber blocks router interception. | Standard sideloading restricted unless ADB is forced open via accessibility/provider bypass. |
| **Unlock Solution** | **Direct Laptop ↔ STB Ethernet** acting as mini-ISP (DHCP + Option 42 NTP + DNS spoof + forged eMudhra TLS proxy + GenieACS) — or router Wi-Fi DNS if unlocked. | [`naviyanka/EnableGreyedADB`](https://github.com/naviyanka/EnableGreyedADB) writes `adb=1` via unprotected `content://com.technicolor.contentprovider`. |
| **Reboot & App Traps** | `pm disable-user` alone reverts stock launcher on reboot → needs **`pm suspend` + `pm disable-user`**. Missing RTC battery resets clock to **1970** (breaks TLS!). | Stock launcher & DVB live TV bindings must stay intact while disabling carrier promo services. |

👉 Read the full engineering postmortem of every dead end and fix in [**`docs/WHY_IT_WAS_HARD.md`**](docs/WHY_IT_WAS_HARD.md).

---

## Use With an AI Coding Assistant (Recommended)

Clone this repo and open it in **Claude Code**, **Gemini CLI**, **Codex**, or **Antigravity**, then paste the contents of [**`PROMPT.md`**](PROMPT.md):

```bash
git clone https://github.com/PranavPC2003/clean-indian-stb.git
cd clean-indian-stb
```

Your assistant will automatically read [`AGENTS.md`](AGENTS.md) and [`PROMPT.md`](PROMPT.md), inspect your PC's network interfaces & ADB environment, tell you the exact physical cable/power steps, unlock ADB safely, debloat without breaking JioTV+/Live TV/remote keys, and verify every change with live TV screenshots.

---

## What Gets Customized

1. **Permanent Wireless ADB (no root):** Enabled via TR-069 (`persist.iwedia.tr.adb.state = enabled`, valid until `2037`) on Jio or `EnableGreyedADB` on Airtel.
2. **Safe Carrier Debloat ([`debloat-jio.txt`](scripts/jio/debloat-jio.txt)):** Disables `com.jio.stbadservice`, OTA updaters, TR-069 clients, and aggressive task killers while keeping **JioTV+, Live TV (`catv`), Jio SSO (`com.media.jio.sso.stb`), Bluetooth remote, and IR volume/power**.
3. **Spotlight Dock & 1080p WebP Backdrops ([`spotlight-dock-backdrops.patch`](launcher/patches/spotlight-dock-backdrops.patch)):**
   - Frosted glass dock transitions smoothly to Row 2 when pressing Down (Row 1 slides up & fades).
   - Per-app 1080p WebP backdrops decoded directly as `RGB_565` in `LruCache` (~12–18 ms decode, zero lag on 2 GB S905X).
4. **Hardware Remote Mapping & Display Calibration:** Maps branded remote keys (`Hotstar`, `Netflix`, `Prime/Voot`, `YouTube`, `JioTV+`, `F1 TV`), unlocks 100% 1:1 pixel mapping, HDMI-CEC, and `YCbCr422` Deep Color.

---

## Safety, Privacy & 1-Command Restore

- **Zero `pm uninstall` on core packages** — everything uses reversible `pm disable-user --user 0` (plus `pm suspend` on the stock Jio launcher).
- **Restore stock launcher anytime:** Run [`scripts/jio/restore.ps1`](scripts/jio/restore.ps1) (or `.sh`).
- **Close ADB when done** if you don't actively need wireless tinkering (`adb shell settings put global adb_enabled 0`).

---

## Credits

- Built on [`Gathin23/cleanyourtv`](https://github.com/Gathin23/cleanyourtv)
- Jio TR-069 / JHS provisioning research inspired by [`sideload-jiostb`](https://github.com/vishalbeniwal/sideload-jiostb) & community discoveries
- Airtel greyed-ADB technique: [`naviyanka/EnableGreyedADB`](https://github.com/naviyanka/EnableGreyedADB)

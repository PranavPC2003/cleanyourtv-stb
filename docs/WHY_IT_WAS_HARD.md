# Why Locked STBs Aren't Plug-and-Play (Real Dead Ends & Fixes)

If you try standard Android TV debloat guides (`CleanYourTV`, *Projectivy* tutorials, or generic ADB scripts) on a **carrier-locked Set-Top Box**, almost every assumption breaks. Using the heavily locked **Jio `JHSC200v3`** (and **Airtel Xstream**) as our real-world testbed, here is what failed in practice — and why decoding the hardest case solves simpler STBs too.

---

## Dead End 1: "Just Enable Developer Options → Network ADB"
* **What happens on retail Android TV:** Settings → About → click Build 7x → Network Debugging ON.
* **What happens on Jio / Airtel:**
  * **Jio STB (`JHSC200v3`, JioOS 2.0):** Developer Options is stripped from the UI. `adbd` only starts if Jio's remote **TR-069 (CWMP)** management server (`acs.oss.jio.com`) pushes `Device.JioSTB.USB.USBDebugging = true`.
  * **Airtel Xstream (Technicolor):** Developer/ADB switches exist in hidden settings but are **locked/greyed out** by carrier policy.

## Dead End 2: "Use the USB Pendrive Bug + Home Router DNS Trick"
Popular community Jio guides rely on plugging in a USB pendrive, opening *My Music → Settings → Eject USB → Internal Storage → Stock Settings → Static DNS* (pointing DNS 1 to your laptop on the home router).
* **Why it failed for us:**
  1. No spare USB pendrive was available; smartphone USB MTP didn't trigger properly on the box; and `My Music → Settings` had no `Eject USB` entry on this firmware build.
  2. Router-based setups fail whenever the incoming fiber cannot be disconnected, guest/AP isolation is active, or the router overrides local DNS/DHCP leases.
* **Fix:** Bypass the pendrive and router completely by plugging an **Ethernet cable directly from your Windows/Linux laptop into the STB** (`Laptop ↔ STB`), turning the laptop into a temporary self-contained DHCP + DNS + NTP + TLS + ACS provisioning server (`192.168.50.1` → `192.168.50.2`).

## Dead End 3: Direct Ethernet Gave `169.254.x.x` (Silent CWMP Refusal)
* Simply plugging an Ethernet cable between a laptop and an STB makes both sides fall back to **APIPA link-local IPs (`169.254.x.x`)**.
* Android's ConnectivityService marks `169.254.x.x` as *"no validated network"*, so the Jio TR-069 daemon **never even attempts** to contact `acs.oss.jio.com`.
* **Fix:** Disabled Windows ICS (`SharedAccess`, which hogs UDP ports 53 & 67), configured a static `192.168.50.1/24` IP on the laptop's Ethernet port, and ran `scripts/jio/jhs_dhcp_ntp.py` to hand the STB `192.168.50.2`.

## Dead End 4: The 1970 Clock Bug (`SSLV3_ALERT_CERTIFICATE_EXPIRED`)
* Many Jio STBs lack a battery-backed RTC. Every time you unplug the 12V power brick to force a cold-boot TR-069 Inform, the clock resets to **January 1970** (or lags behind).
* Because the STB connects to the ACS over HTTPS (`8443` / `9443`), OpenSSL immediately rejects the TLS handshake certificate as expired or *"not yet valid"*.
* **Fix:**
  1. `jhs_dhcp_ntp.py` serves **DHCP Option 42** + a live **UDP:123 NTP server** so the STB syncs its clock *before* touching TLS.
  2. `forge_emudhra_chain.py` anchors a forged `acs.oss.jio.com` leaf cert on an intermediate CA cross-signed by Sectigo's built-in root (`AAA Certificate Services`), widened across the full intermediate validity window, and served via `pass_front.py` (which also spoofs Jio's `FTTH` AES-CBC network check).

## Dead End 5: Launcher Re-Appearances & Silent App Breakages After Unlock
Even after `adb connect <ip>:5555` succeeded:
1. **No Package Installer UI:** Jio removed the GUI installer, so every APK (`CleanYourTV`, `Stremio`, `F1 TV`) must be pushed via `adb install`.
2. **Stock Launcher Comes Back on Reboot:** `pm disable-user` alone wasn't sticky across reboots on `JHSC200` — the stock launcher (`com.iwedia.ui.rjio.launcher.reliance`) needed **`pm suspend` + `pm disable-user` + `cmd package set-home-activity`**.
3. **JioTV+ Crash & SSL Errors:** Disabling `com.media.jio.sso.stb` crashed JioTV+; setting AdGuard Private DNS over DoT port `853` (blocked/unstable on some ISP routes) stalled apps; and RTC drift broke Hotstar/YouTube logins until `cmd alarm set-time` synced the clock.

Documenting all five traps inside this repo means neither you nor your AI assistant has to rediscover them from scratch.

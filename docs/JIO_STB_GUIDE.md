# Reliance Jio STB Guide (`JHSC200` / `JMSC200`)

Choose the path that matches your box and tools:
* **Path A — Direct Laptop ↔ STB Ethernet (Recommended for `JHSC200` or when USB/Router tricks fail)**
* **Path B — Home Wi-Fi Router + USB Settings Bug (`JMSC200A` / `JMSB200A`)**

---

## Path A: Direct Laptop ↔ STB Ethernet (No Pendrive, No Router Changes)

When the box has no USB `Eject USB` menu, no spare pendrive, or your fiber router won't let you hijack DNS cleanly, connect an **Ethernet cable straight from your laptop to the STB**:

1. **Prepare Host (Windows Admin PowerShell):**
   * Stop Windows ICS (`SharedAccess`) so UDP ports `53` and `67` are free.
   * Assign your laptop Ethernet adapter static IP `192.168.50.1/24` (prevents `169.254.x.x` APIPA, which stops CWMP).
   * Allow firewall ports TCP `7547, 8443, 9443, 5555` and UDP `53, 67, 123`.
2. **Generate Forged ACS TLS Chain:**
   ```sh
   pip install cryptography dnslib pycryptodome
   python scripts/jio/forge_emudhra_chain.py --out scripts/jio/forged_chain.pem
   ```
3. **Start Mini-ISP Daemons:**
   * `docker compose -f scripts/jio/docker-compose.yml up -d` (GenieACS CWMP on `:7547` / NBI on `:7557`)
   * `python scripts/jio/jhs_dhcp_ntp.py` (DHCP `192.168.50.2` + Option 42 NTP + UDP `:123` clock sync)
   * `python scripts/jio/jhs_dns.py` (Spoofs `acs.oss.jio.com` → `192.168.50.1`; forwards Google checks; **never** intercepts `api.jio.com`)
   * `python scripts/jio/pass_front.py --ports 8443,9443 --cert scripts/jio/forged_chain.pem`
4. **Trigger TR-069 Inform & Queue ADB Unlock:**
   * Unplug the STB 12V power brick for 5 seconds and replug with Ethernet attached.
   * Watch GenieACS (`:7557`) for the STB Inform, then push:
     * `Device.JioSTB.USB.USBDebugging = true`
     * `Device.JioSTB.USB.DebugValidityDate = 2037-01-01T00:00:00.000Z`
     * `Device.JioSTB.FOTA.Disable = true`
   * Cold-reboot once more, disconnect Ethernet, reconnect the STB to home Wi-Fi, find its LAN IP, and run:
     ```sh
     adb connect <STB_IP>:5555
     ```
   * Accept **"Allow USB debugging?"** on your TV screen!

---

## Path B: Home Wi-Fi Router + USB Bug (`JMSC200A`)

1. Connect PC and STB to the **same Wi-Fi** (not Guest Wi-Fi).
2. Plug a USB pendrive → *My Music → Settings → Eject USB → Internal Storage → Apps → Stock Settings → Network → Static IP → set DNS 1 = `<PC_IP>`*.
3. Run GenieACS + `jhs_dns.py` + `pass_front.py`, reboot STB, accept debugging prompt.

---

## Post-Unlock Setup (Once `adb devices` Shows `device`)

```powershell
$STB = "<STB_IP>:5555"

# 1. Back up current packages
adb -s $STB shell pm list packages -f > jio_packages_backup.txt

# 2. Apply safe user-space debloat (never pm uninstall!)
Get-Content .\scripts\jio\debloat-jio.txt | Where-Object { $_ -and $_ -notmatch '^#' } | ForEach-Object {
    $pkg = ($_ -split '#')[0].Trim()
    if ($pkg) { adb -s $STB shell pm disable-user --user 0 $pkg }
}

# 3. Install CleanYourTV APK (32-bit armeabi-v7a compatible) & push config
adb -s $STB install -r path\to\cleanyourtv-launcher.apk
adb -s $STB push .\launcher\config.example.json /sdcard/Android/data/com.gathin.tvhome/files/config.json
adb -s $STB push .\launcher\config.example.json /sdcard/config.json

# 4. Lock Home to CleanYourTV (suspend + disable stock launcher so reboot doesn't revert it)
adb -s $STB shell pm suspend --user 0 com.iwedia.ui.rjio.launcher.reliance
adb -s $STB shell pm disable-user --user 0 com.iwedia.ui.rjio.launcher.reliance
adb -s $STB shell cmd package set-home-activity com.gathin.tvhome/.MainActivity
adb -s $STB shell am start -n com.gathin.tvhome/.MainActivity
```

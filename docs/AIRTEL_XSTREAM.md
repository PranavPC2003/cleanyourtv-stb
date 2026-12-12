# Airtel Xstream Box Guide (Technicolor Android 11)

While Jio STBs lock ADB behind TR-069 (`acs.oss.jio.com`), **Airtel Xstream Smart Boxes** typically lock or **grey out** the USB/Network Debugging toggle inside Android Developer Options.

---

## 1. Unlocking Greyed-Out ADB

* **Tool:** [`naviyanka/EnableGreyedADB`](https://github.com/naviyanka/EnableGreyedADB)
* **How it works:** Exploits an unprotected Technicolor content provider (`content://com.technicolor.contentprovider`) via an Accessibility Service helper APK to programmatically set `adb=1`.
* **Workflow:**
  1. Transfer/sideload the `EnableGreyedADB` APK onto the Airtel box (via *Send Files to TV* / file manager if Play Store is accessible).
  2. Enable its Accessibility permission briefly to flip the internal ADB flag.
  3. Connect from your PC on the same Wi-Fi/subnet:
     ```sh
     adb connect <AIRTEL_BOX_IP>:5555
     adb devices -l
     ```
  4. Turn off/remove the helper accessibility service once `adb` is confirmed working.

---

## 2. Discovering Exact Carrier Packages (Before Disabling Anything)

Airtel firmware builds vary between **Technicolor**, **Skyworth**, and **SDMC** revisions. Always dump your box's exact packages before running any disable commands:

```sh
adb -s <AIRTEL_BOX_IP>:5555 shell pm list packages -f | sort > airtel_packages_backup.txt
adb -s <AIRTEL_BOX_IP>:5555 shell cmd package resolve-activity --brief -c android.intent.category.HOME
```

Look for:
* **Stock Launcher:** e.g. `com.airtel.*` launcher or Google TV `launcherx` / Technicolor partner customizer.
* **Keep-List (Do NOT Disable):**
  * Airtel Xstream / Live TV / DVB tuner & smartcard/CA packages
  * Bluetooth remote (`rcu` / `bt`) & IR blaster services
  * `com.android.tv.settings`, `com.google.android.gms` (if Play Services are used)
* **Safe Disable Candidates:**
  * Carrier promo/ad engines, analytics/loggers, diagnostic agents, and unused preloads — disabled strictly with `pm disable-user --user 0 <pkg>` (never `pm uninstall`).

---

## 3. Replacing Home & Testing Safely

1. Install CleanYourTV (`com.gathin.tvhome`) via `adb install`.
2. Verify it launches manually:
   ```sh
   adb -s <AIRTEL_BOX_IP>:5555 shell am start -n com.gathin.tvhome/.MainActivity
   ```
3. Only after verifying all live TV/OTT apps work from CleanYourTV, suspend/disable the stock launcher and set `com.gathin.tvhome/.MainActivity` as default Home (keep the 1-line `pm enable` restore command handy).
4. See [`scripts/airtel/debloat-airtel.template.txt`](../scripts/airtel/debloat-airtel.template.txt) for a starter checklist.

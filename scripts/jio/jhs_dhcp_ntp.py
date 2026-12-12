#!/usr/bin/env python3
"""
jhs_dhcp_ntp.py — DHCP + NTP server for Jio JHS-series STB unlock.

Fixes over the old dhcp_server.py:
  1. Assigns 192.168.50.0/24 subnet (not APIPA 169.254.x.x)
     Android's connectivity stack treats 169.254.x.x as link-local/no-internet
     and refuses to start CWMP provisioning jobs.
  2. Includes DHCP Option 42 (NTP server) pointing to laptop IP.
     JHS STBs have no battery-backed RTC; without NTP the clock resets to 1970
     on cold power-cycle, making OpenSSL reject the forged cert as not-yet-valid.
  3. Correct subnet mask (255.255.255.0) and broadcast (192.168.50.255).
  4. Also serves an NTP server on UDP :123 so the STB can sync its clock.
"""

import socket
import struct
import time
import threading
import sys

import os
SERVER_IP   = os.environ.get("STB_HOST_IP", "192.168.50.1")   # Laptop's Ethernet IP
CLIENT_IP   = os.environ.get("STB_CLIENT_IP", "192.168.50.2") # Fixed lease for the STB
LAPTOP_MAC  = os.environ.get("STB_IFACE_OUI", "00:00:00")     # Optional: OUI prefix to ignore own broadcasts

DHCPDISCOVER = 1
DHCPOFFER    = 2
DHCPREQUEST  = 3
DHCPACK      = 5

MAGIC_COOKIE = b"\x63\x82\x53\x63"

def log(msg):
    ts = time.strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)

def ip4(s):
    return socket.inet_aton(s)

def u32(n):
    return struct.pack("!I", n)

# ─── DHCP packet builder ─────────────────────────────────────────────────────

def build_reply(request, msg_type):
    xid   = request[4:8]
    giaddr = request[24:28]
    chaddr = request[28:44]

    pkt = bytearray()
    pkt.append(2)                  # BOOTREPLY
    pkt.append(1)                  # Ethernet
    pkt.append(6)                  # hlen
    pkt.append(0)                  # hops
    pkt.extend(xid)
    pkt.extend(b"\x00\x00")       # secs
    pkt.extend(b"\x80\x00")       # flags: broadcast
    pkt.extend(b"\x00\x00\x00\x00")  # ciaddr
    pkt.extend(ip4(CLIENT_IP))    # yiaddr
    pkt.extend(b"\x00\x00\x00\x00")  # siaddr
    pkt.extend(giaddr)
    pkt.extend(chaddr)
    pkt.extend(b"\x00" * 64)      # sname
    pkt.extend(b"\x00" * 128)     # file
    pkt.extend(MAGIC_COOKIE)

    # Option 53: DHCP message type
    pkt += bytes([53, 1, msg_type])
    # Option 54: Server identifier
    pkt += bytes([54, 4]) + ip4(SERVER_IP)
    # Option 51: Lease time 24h
    pkt += bytes([51, 4]) + u32(86400)
    # Option 1: Subnet mask 255.255.255.0
    pkt += bytes([1, 4]) + ip4("255.255.255.0")
    # Option 28: Broadcast
    pkt += bytes([28, 4]) + ip4("192.168.50.255")
    # Option 3: Router = laptop
    pkt += bytes([3, 4]) + ip4(SERVER_IP)
    # Option 6: DNS = laptop (we spoof acs.oss.jio.com there)
    pkt += bytes([6, 4]) + ip4(SERVER_IP)
    # Option 42: NTP = laptop
    pkt += bytes([42, 4]) + ip4(SERVER_IP)
    # Option 255: End
    pkt += bytes([255])

    while len(pkt) < 300:
        pkt += b"\x00"

    return bytes(pkt)

def parse_opts(data):
    if len(data) < 240 or data[236:240] != MAGIC_COOKIE:
        return {}
    opts, i = {}, 240
    while i < len(data):
        o = data[i]
        if o == 0: i += 1; continue
        if o == 255 or i + 1 >= len(data): break
        l = data[i + 1]; opts[o] = data[i+2:i+2+l]; i += 2 + l
    return opts

# ─── DHCP server ─────────────────────────────────────────────────────────────

def dhcp_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    try:
        sock.bind(("0.0.0.0", 67))
    except OSError as e:
        print(f"[DHCP] FATAL: Cannot bind port 67: {e}")
        print("[DHCP] Is Windows ICS (SharedAccess) still running? Kill it first.")
        sys.exit(1)

    out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    out.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    out.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    # Bind to 0.0.0.0 so this works even when the static IP is still "Tentative"
    # (Windows marks new IPs as Tentative while the cable is disconnected;
    #  binding a specific IP fails with WinError 10049 until it becomes Preferred)
    out.bind(("0.0.0.0", 0))

    log(f"[DHCP] Listening on 0.0.0.0:67 | Server: {SERVER_IP} | Lease: {CLIENT_IP}")

    while True:
        try:
            data, addr = sock.recvfrom(2048)
            if len(data) < 240: continue
            opts = parse_opts(data)
            mtype = opts.get(53, b"\x00")[0]
            mac = ":".join(f"{b:02x}" for b in data[28:34])

            if mac.startswith(LAPTOP_MAC):
                continue  # ignore own broadcasts

            if mtype == DHCPDISCOVER:
                log(f"[DHCP] >>>DISCOVER from {mac}<<<")
                pkt = build_reply(data, DHCPOFFER)
                out.sendto(pkt, ("192.168.50.255", 68))
                out.sendto(pkt, ("255.255.255.255", 68))
                log(f"[DHCP] OFFER sent -> {CLIENT_IP} (NTP Option42={SERVER_IP})")

            elif mtype == DHCPREQUEST:
                log(f"[DHCP] >>>REQUEST from {mac}<<<")
                pkt = build_reply(data, DHCPACK)
                out.sendto(pkt, ("192.168.50.255", 68))
                out.sendto(pkt, ("255.255.255.255", 68))
                log(f"[DHCP] ACK sent -> STB is {CLIENT_IP}  *** LEASE GRANTED ***")

        except Exception as e:
            log(f"[DHCP] Error: {e}")

# ─── NTP server (SNTP v4, stratum 1) ─────────────────────────────────────────

NTP_EPOCH_DELTA = 2208988800  # seconds between 1900-01-01 and 1970-01-01

def ntp_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind(("0.0.0.0", 123))
    except OSError as e:
        log(f"[NTP] WARNING: Cannot bind port 123: {e} (NTP sync may fail)")
        return

    log(f"[NTP] Listening on 0.0.0.0:123 — serving real wall-clock time to STB")

    while True:
        try:
            data, addr = sock.recvfrom(1024)
            if len(data) < 48:
                continue

            recv_ts = time.time() + NTP_EPOCH_DELTA

            # Parse client's transmit timestamp (bytes 40-47) to echo back as originate
            orig = struct.unpack("!Q", data[40:48])[0]

            now_ntp = int(time.time()) + NTP_EPOCH_DELTA

            resp = bytearray(48)
            resp[0] = 0x24          # LI=0, VN=4, Mode=4 (server)
            resp[1] = 1             # Stratum 1 (primary)
            resp[2] = 0             # Poll
            resp[3] = 0xEC          # Precision -20
            # Root delay, root dispersion, ref ID "LOCL"
            struct.pack_into("!I", resp, 4, 0)
            struct.pack_into("!I", resp, 8, 0)
            resp[12:16] = b"LOCL"
            # Reference timestamp
            struct.pack_into("!Q", resp, 16, now_ntp << 32)
            # Originate = client's transmit
            struct.pack_into("!Q", resp, 24, orig)
            # Receive timestamp
            struct.pack_into("!Q", resp, 32, int(recv_ts) << 32)
            # Transmit timestamp
            xmit = time.time() + NTP_EPOCH_DELTA
            struct.pack_into("!Q", resp, 40, int(xmit) << 32)

            sock.sendto(bytes(resp), addr)
            log(f"[NTP] Served time to {addr[0]} (NTP epoch: {now_ntp})")

        except Exception as e:
            log(f"[NTP] Error: {e}")

# ─── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    log("=" * 60)
    log("JHS DHCP+NTP Server  |  192.168.50.1 -> STB @ 192.168.50.2")
    log("=" * 60)

    t_ntp = threading.Thread(target=ntp_server, daemon=True)
    t_ntp.start()

    dhcp_server()   # blocks in main thread

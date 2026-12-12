#!/usr/bin/env python3
"""
jhs_dns.py — DNS spoofer for Jio JHS-series STB unlock.

Intercepts:
  acs.oss.jio.com        -> 192.168.50.1  (our fake ACS / TLS proxy)
  *.jiostb.com           -> 192.168.50.1
  *.oss.jio.com          -> 192.168.50.1

Forwards all other queries upstream so the STB's Google connectivity
check (www.google.com) succeeds through the laptop's NAT.

Do NOT intercept api.jio.com (49.40.8.154) — that breaks JioTV/JioCinema.
"""

import socket
import threading
import sys
import time

try:
    from dnslib import DNSRecord, DNSHeader, RR, A, QTYPE
except ImportError:
    sys.exit("dnslib not installed. Run: pip install dnslib")

SERVER_IP = "192.168.50.1"

# Domains we hijack -> point to our fake ACS
SPOOF_SUFFIXES = [
    "acs.oss.jio.com",
    ".jiostb.com",
    ".oss.jio.com",
]

UPSTREAM_DNS = ["8.8.8.8", "1.1.1.1", "8.8.4.4"]

PROTECTED_DOMAINS = ["api.jio.com"]  # must NOT be intercepted

def log(msg):
    ts = time.strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)

def should_spoof(qname):
    q = qname.lower()
    for p in PROTECTED_DOMAINS:
        if q == p or q.endswith("." + p):
            return False
    for s in SPOOF_SUFFIXES:
        if q == s or q.endswith("." + s):
            return True
    return False

def forward(data):
    for up in UPSTREAM_DNS:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(2.0)
            s.sendto(data, (up, 53))
            resp, _ = s.recvfrom(4096)
            s.close()
            return resp
        except Exception:
            pass
    return None

def handle(data, addr, sock):
    try:
        req = DNSRecord.parse(data)
        qname = str(req.q.qname).rstrip(".")
        qtype = QTYPE.get(req.q.qtype, "")

        if should_spoof(qname):
            if qtype == "A":
                log(f"[DNS] SPOOF  {qname} -> {SERVER_IP}")
                reply = DNSRecord(DNSHeader(id=req.header.id, qr=1, aa=1, ra=1), q=req.q)
                reply.add_answer(RR(req.q.qname, QTYPE.A, rdata=A(SERVER_IP), ttl=30))
                sock.sendto(reply.pack(), addr)
            else:
                # Return empty NODATA for AAAA etc so STB doesn't try IPv6 ACS
                reply = DNSRecord(DNSHeader(id=req.header.id, qr=1, aa=1, ra=1), q=req.q)
                sock.sendto(reply.pack(), addr)
            return

        # Forward
        resp = forward(data)
        if resp:
            sock.sendto(resp, addr)
        else:
            # SERVFAIL
            reply = DNSRecord(DNSHeader(id=req.header.id, qr=1, rcode=2), q=req.q)
            sock.sendto(reply.pack(), addr)
    except Exception as e:
        log(f"[DNS] Error handling {addr}: {e}")

def dns_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind(("0.0.0.0", 53))
    except OSError as e:
        log(f"[DNS] FATAL: Cannot bind port 53: {e}")
        log("[DNS] Is Windows ICS (SharedAccess) still running? Kill it first.")
        sys.exit(1)

    log(f"[DNS] Listening on 0.0.0.0:53")
    log(f"[DNS] Spoofing: {', '.join(SPOOF_SUFFIXES)}")
    log(f"[DNS] Protected (not spoofed): {', '.join(PROTECTED_DOMAINS)}")
    log(f"[DNS] Upstream forwarding to: {', '.join(UPSTREAM_DNS)}")

    while True:
        try:
            data, addr = sock.recvfrom(4096)
            t = threading.Thread(target=handle, args=(data, addr, sock), daemon=True)
            t.start()
        except Exception as e:
            log(f"[DNS] Recv error: {e}")

if __name__ == "__main__":
    dns_server()

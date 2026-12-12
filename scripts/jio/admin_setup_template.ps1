# Sanitized Host Setup Script for Jio JHS Direct-Ethernet Unlock
# Run as Administrator in PowerShell.
param(
    [Parameter(Mandatory=$true)]
    [string]$StbIface,   # Adapter plugged into STB via Ethernet (e.g. "Ethernet 2")
    [Parameter(Mandatory=$true)]
    [string]$NetIface    # Internet-connected adapter (e.g. "Wi-Fi" or USB tether)
)

$ErrorActionPreference = "Stop"
$RepoDir = $PSScriptRoot
$LaptopIp = "192.168.50.1"

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]"Administrator")) {
    Write-Error "Run this script from an Administrator PowerShell."
    exit 1
}

# 1. Free UDP 53 & 67 from Windows ICS
Stop-Service -Name SharedAccess -Force -ErrorAction SilentlyContinue
Set-Service -Name SharedAccess -StartupType Disabled -ErrorAction SilentlyContinue

# 2. Configure 192.168.50.1/24 on STB Ethernet adapter (avoids 169.254.x.x APIPA)
netsh interface ip set address name="$StbIface" static $LaptopIp 255.255.255.0 | Out-Null

# 3. Allow DHCP, DNS, NTP, CWMP, TLS, ADB ports
Remove-NetFirewallRule -DisplayName "CleanSTB-TCP", "CleanSTB-UDP" -ErrorAction SilentlyContinue
New-NetFirewallRule -DisplayName "CleanSTB-TCP" -Direction Inbound -Protocol TCP -LocalPort @(7547, 8443, 9443, 5555) -Action Allow -Profile Any | Out-Null
New-NetFirewallRule -DisplayName "CleanSTB-UDP" -Direction Inbound -Protocol UDP -LocalPort @(53, 67, 123) -Action Allow -Profile Any | Out-Null

Write-Host "Host network ready on $StbIface ($LaptopIp) -> internet via $NetIface." -ForegroundColor Green
Write-Host "Next: start docker-compose.yml, jhs_dhcp_ntp.py, jhs_dns.py, and pass_front.py, then power-cycle STB." -ForegroundColor Cyan

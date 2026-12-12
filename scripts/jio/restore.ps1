# Restore Stock Jio STB Launcher & Re-enable Disabled Packages
param(
    [Parameter(Mandatory=$true)]
    [string]$StbTarget # Example: 192.168.1.50:5555
)

$StockLauncher = "com.iwedia.ui.rjio.launcher.reliance"

Write-Host "Restoring stock launcher on $StbTarget..." -ForegroundColor Cyan
adb -s $StbTarget shell pm unsuspend --user 0 $StockLauncher
adb -s $StbTarget shell pm enable --user 0 $StockLauncher
adb -s $StbTarget shell cmd package set-home-activity "$StockLauncher/.MainActivity"

$listPath = Join-Path $PSScriptRoot "debloat-jio.txt"
Get-Content $listPath | Where-Object { $_ -and $_ -notmatch '^#' } | ForEach-Object {
    $pkg = ($_ -split '#')[0].Trim()
    if ($pkg) {
        adb -s $StbTarget shell pm enable --user 0 $pkg
    }
}

Write-Host "Done. Rebooting or pressing HOME will return to stock Jio launcher." -ForegroundColor Green

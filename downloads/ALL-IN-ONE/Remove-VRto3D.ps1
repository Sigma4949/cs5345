# Removes the VRto3D program only. Matches by the word VRto3D.
$ErrorActionPreference = "Continue"
$pattern = "VRto3D"
Write-Host "=== Removing $pattern ===" -ForegroundColor Cyan

# 1. Stop running processes
$procs = Get-Process | Where-Object { $_.ProcessName -like "*$pattern*" }
foreach ($p in $procs) {
    Write-Host "Stopping process: $($p.ProcessName) ($($p.Id))"
    Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
}
if (-not $procs) { Write-Host "No running processes found." }

# 2. Run the official uninstaller
$roots = @(
    "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*",
    "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*",
    "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
)
$found = $false
foreach ($r in $roots) {
    Get-ItemProperty $r -ErrorAction SilentlyContinue |
        Where-Object { $_.DisplayName -like "*$pattern*" } |
        ForEach-Object {
            $found = $true
            Write-Host "Found: $($_.DisplayName)"
            $cmd = $_.QuietUninstallString
            if (-not $cmd) { $cmd = $_.UninstallString }
            if ($cmd) {
                Write-Host "Running uninstaller: $cmd"
                Start-Process cmd.exe -ArgumentList "/c `"$cmd`"" -Wait
            }
        }
}
if (-not $found) { Write-Host "Program not found in the installed programs list." }

# 3. Remove autostart entries
$runKeys = @(
    "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run",
    "HKLM:\Software\Microsoft\Windows\CurrentVersion\Run"
)
foreach ($k in $runKeys) {
    $props = Get-ItemProperty $k -ErrorAction SilentlyContinue
    if ($props) {
        $props.PSObject.Properties | Where-Object { $_.Name -like "*$pattern*" -or ([string]$_.Value) -like "*$pattern*" } | ForEach-Object {
            Write-Host "Removing autostart entry: $($_.Name)"
            Remove-ItemProperty -Path $k -Name $_.Name -ErrorAction SilentlyContinue
        }
    }
}

# 4. Remove leftover folders
$dirs = @("$env:ProgramFiles", "${env:ProgramFiles(x86)}", "$env:LOCALAPPDATA", "$env:APPDATA", "$env:USERPROFILE\Downloads")
foreach ($d in $dirs) {
    if ($d -and (Test-Path $d)) {
        Get-ChildItem -Path $d -Directory -Filter "*$pattern*" -ErrorAction SilentlyContinue | ForEach-Object {
            Write-Host "Removing folder: $($_.FullName)"
            Remove-Item -Path $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
        }
    }
}

Write-Host ""
Write-Host "Done. Restart the computer and check that the VRto3D window is gone." -ForegroundColor Green
Read-Host "Press Enter to close this window"

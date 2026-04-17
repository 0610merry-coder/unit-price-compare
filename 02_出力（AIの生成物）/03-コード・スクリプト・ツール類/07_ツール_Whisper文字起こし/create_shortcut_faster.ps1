$ErrorActionPreference = "Stop"

$wshell = New-Object -ComObject WScript.Shell
$desktop = [System.Environment]::GetFolderPath("Desktop")
$shortcutBaseName = -join ([char[]](0x6587, 0x5B57, 0x8D77, 0x3053, 0x3057, 0x30C4, 0x30FC, 0x30EB))
$shortcutName = "$shortcutBaseName.lnk"
$shortcutPath = Join-Path $desktop $shortcutName

$appPath = Join-Path $PSScriptRoot "app_faster.py"
$pythonPath = Join-Path $PSScriptRoot "venv\Scripts\python.exe"

$shortcut = $wshell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = "cmd.exe"
$shortcut.Arguments = "/k cd /d `"$PSScriptRoot`" && `"$pythonPath`" -m streamlit run `"$appPath`""
$shortcut.WorkingDirectory = $PSScriptRoot
$shortcut.IconLocation = "cmd.exe"
$shortcut.Save()

Write-Host "Shortcut created: $shortcutPath"

$wshell = New-Object -ComObject WScript.Shell
$shortcut = $wshell.CreateShortcut("$env:USERPROFILE\Desktop\文字起こしツール起動.lnk")
$shortcut.TargetPath = "cmd.exe"
$shortcut.Arguments = "/k `"cd /d `"$PSScriptRoot`" && venv\Scripts\streamlit run app.py`""
$shortcut.WorkingDirectory = "$PSScriptRoot"
$shortcut.IconLocation = "cmd.exe"
$shortcut.Save()

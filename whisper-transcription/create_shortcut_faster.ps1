$wshell = New-Object -ComObject WScript.Shell
$shortcut = $wshell.CreateShortcut("$env:USERPROFILE\Desktop\文字起こし（高速版_turbo）.lnk")
$shortcut.TargetPath = "cmd.exe"
$shortcut.Arguments = "/k `"cd /d `"$env:USERPROFILE\Desktop\AI作業用フォルダ\whisper-transcription`" && venv\Scripts\streamlit run app_faster.py`""
$shortcut.WorkingDirectory = "$env:USERPROFILE\Desktop\AI作業用フォルダ\whisper-transcription"
$shortcut.IconLocation = "cmd.exe"
$shortcut.Save()

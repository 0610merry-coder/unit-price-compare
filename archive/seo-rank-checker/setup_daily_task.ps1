param(
    [string]$TaskName = "SEO Rank Checker Daily",
    [string]$At = "09:00"
)

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RunnerPath = Join-Path $ScriptDir "run_daily.ps1"

if (-not (Test-Path -LiteralPath $RunnerPath)) {
    throw "run_daily.ps1 was not found: $RunnerPath"
}

$Action = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$RunnerPath`"" `
    -WorkingDirectory $ScriptDir

$Trigger = New-ScheduledTaskTrigger -Daily -At $At
$Settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Hours 2)

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description "Runs the local SEO rank checker every day." `
    -Force | Out-Null

Write-Host "Registered task: $TaskName"
Write-Host "Schedule: daily at $At"
Write-Host "Runner: $RunnerPath"

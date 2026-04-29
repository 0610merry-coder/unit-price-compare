$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

$ConfigPath = Join-Path $ScriptDir "rank_config.json"
if (-not (Test-Path -LiteralPath $ConfigPath)) {
    throw "rank_config.json was not found: $ConfigPath"
}

$Config = Get-Content -LiteralPath $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json

$LogsDir = Join-Path $ScriptDir "logs"
New-Item -ItemType Directory -Force -Path $LogsDir | Out-Null

function Get-ConfigValue {
    param(
        [object]$TargetConfig,
        [object]$RootConfig,
        [string]$Name,
        [object]$DefaultValue
    )

    if ($null -ne $TargetConfig -and
        $TargetConfig.PSObject.Properties.Name -contains $Name -and
        $null -ne $TargetConfig.$Name -and
        [string]$TargetConfig.$Name -ne "") {
        return $TargetConfig.$Name
    }

    if ($null -ne $RootConfig -and
        $RootConfig.PSObject.Properties.Name -contains $Name -and
        $null -ne $RootConfig.$Name -and
        [string]$RootConfig.$Name -ne "") {
        return $RootConfig.$Name
    }

    return $DefaultValue
}

function Resolve-FromScriptDir {
    param([string]$PathValue)

    if ([System.IO.Path]::IsPathRooted($PathValue)) {
        return $PathValue
    }
    return Join-Path $ScriptDir $PathValue
}

function ConvertTo-SafeName {
    param([string]$Value)

    if ([string]::IsNullOrWhiteSpace($Value)) {
        return "target"
    }

    $Safe = $Value -replace '[\\/:*?"<>|]+', '_' -replace '\s+', '_'
    $Safe = $Safe.Trim("._ ")
    if ($Safe.Length -gt 60) {
        $Safe = $Safe.Substring(0, 60)
    }
    if ([string]::IsNullOrWhiteSpace($Safe)) {
        return "target"
    }
    return $Safe
}

$PythonPath = if ($Config.pythonPath) { [string]$Config.pythonPath } else { "python" }
$IsMultiTarget = $Config.PSObject.Properties.Name -contains "targets"
$Targets = if ($IsMultiTarget) { @($Config.targets) } else { @($Config) }

if ($Targets.Count -eq 0) {
    throw "No targets found in rank_config.json"
}

$LogPath = Join-Path $LogsDir ("seo_rank_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".log")
$RunStartedAt = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
"SEO rank checker started: $RunStartedAt" | Out-File -LiteralPath $LogPath -Encoding UTF8

$Failures = @()
$Completed = 0

foreach ($TargetConfig in $Targets) {
    $EnabledValue = Get-ConfigValue $TargetConfig $Config "enabled" $true
    if (($EnabledValue -is [bool] -and -not $EnabledValue) -or ([string]$EnabledValue).ToLowerInvariant() -eq "false") {
        $TargetNameForSkip = Get-ConfigValue $TargetConfig $Config "name" "target"
        "Skipping disabled target: $TargetNameForSkip" | Add-Content -LiteralPath $LogPath -Encoding UTF8
        continue
    }

    $TargetUrl = [string](Get-ConfigValue $TargetConfig $Config "target" "")
    if ([string]::IsNullOrWhiteSpace($TargetUrl)) {
        throw "Target URL is missing in rank_config.json"
    }

    $TargetName = [string](Get-ConfigValue $TargetConfig $Config "name" $TargetUrl)
    $SafeTargetName = ConvertTo-SafeName $TargetName
    $Engine = [string](Get-ConfigValue $TargetConfig $Config "engine" "google")
    $MaxRank = [string](Get-ConfigValue $TargetConfig $Config "maxRank" 50)
    $SleepSeconds = [string](Get-ConfigValue $TargetConfig $Config "sleepSeconds" 8)
    $SaveHtml = Get-ConfigValue $TargetConfig $Config "saveHtml" $false
    $BaseOutputDir = Resolve-FromScriptDir ([string](Get-ConfigValue $TargetConfig $Config "outputDir" "outputs"))
    $OutputDir = if ($IsMultiTarget) { Join-Path $BaseOutputDir $SafeTargetName } else { $BaseOutputDir }
    New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

    $CheckerArgs = @(
        ".\seo_rank_checker.py",
        "--engine", $Engine,
        "--target", $TargetUrl,
        "--max-rank", $MaxRank,
        "--sleep", $SleepSeconds,
        "--output-dir", $OutputDir
    )

    $HasKeywords = $false
    $KeywordsFileValue = [string](Get-ConfigValue $TargetConfig $Config "keywordsFile" "")
    if (-not [string]::IsNullOrWhiteSpace($KeywordsFileValue)) {
        $KeywordsPath = Resolve-FromScriptDir $KeywordsFileValue
        if (-not (Test-Path -LiteralPath $KeywordsPath)) {
            throw "Keywords file was not found for ${TargetName}: $KeywordsPath"
        }
        $CheckerArgs += @("--keywords-file", $KeywordsPath)
        $HasKeywords = $true
    }

    if ($TargetConfig.PSObject.Properties.Name -contains "keywords") {
        foreach ($Keyword in @($TargetConfig.keywords)) {
            if (-not [string]::IsNullOrWhiteSpace([string]$Keyword)) {
                $CheckerArgs += @("--keyword", [string]$Keyword)
                $HasKeywords = $true
            }
        }
    }

    if (-not $HasKeywords) {
        throw "No keywords configured for ${TargetName}"
    }

    if ($SaveHtml -eq $true -or ([string]$SaveHtml).ToLowerInvariant() -eq "true") {
        $CheckerArgs += "--save-html"
    }

    $Header = "`n===== Target: $TargetName / $TargetUrl / $Engine ====="
    $Header | Add-Content -LiteralPath $LogPath -Encoding UTF8
    Write-Host "Checking target: $TargetName ($TargetUrl)"

    & $PythonPath @CheckerArgs *>> $LogPath
    $ExitCode = $LASTEXITCODE

    if ($ExitCode -ne 0) {
        $Failures += "${TargetName} (exit code $ExitCode)"
        "FAILED: ${TargetName} (exit code $ExitCode)" | Add-Content -LiteralPath $LogPath -Encoding UTF8
        Write-Host "Failed: $TargetName"
        continue
    }

    $Completed += 1
    "DONE: $TargetName" | Add-Content -LiteralPath $LogPath -Encoding UTF8
}

if ($Failures.Count -gt 0) {
    Write-Host "SEO rank checker finished with failures. Log: $LogPath"
    Write-Host ("Failed targets: " + ($Failures -join ", "))
    exit 1
}

Write-Host "SEO rank checker finished. Completed targets: $Completed. Log: $LogPath"

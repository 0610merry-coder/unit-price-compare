param(
    [Parameter(Mandatory = $true)]
    [string]$Path
)

[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)

$MaxParagraphLength = 54

function Split-Sentences {
    param([string]$Text)

    $sentences = [System.Collections.Generic.List[string]]::new()
    $current = ''

    foreach ($char in $Text.ToCharArray()) {
        $current += $char

        if ($char -eq [char]0x3002 -or $char -eq [char]0xFF01 -or $char -eq [char]0xFF1F) {
            $sentences.Add($current)
            $current = ''
        }
    }

    if ($current.Length -gt 0) {
        $sentences.Add($current)
    }

    return $sentences
}

function Format-Text {
    param(
        [string]$Text,
        [string]$Prefix = ''
    )

    $cleanText = $Text.Trim()
    if ($cleanText.Length -eq 0) {
        return ''
    }

    if ((($cleanText -replace '\s', '')).Length -le $MaxParagraphLength) {
        return $Prefix + $cleanText
    }

    $sentences = Split-Sentences $cleanText
    if ($sentences.Count -le 1) {
        return $Prefix + $cleanText
    }

    $lines = [System.Collections.Generic.List[string]]::new()
    foreach ($sentence in $sentences) {
        $trimmedSentence = $sentence.Trim()
        if ($trimmedSentence.Length -gt 0) {
            $lines.Add($Prefix + $trimmedSentence)
        }
    }

    return ($lines -join "  `n")
}

function Format-Bullet {
    param([string]$Line)

    $match = [regex]::Match($Line, '^(\s*-\s+)(.*)$')
    if (-not $match.Success) {
        return Format-Text $Line
    }

    return Format-Text -Text $match.Groups[2].Value.Trim() -Prefix $match.Groups[1].Value
}

function Format-Block {
    param([string]$Block)

    $trimmed = $Block.Trim("`n")
    if ($trimmed.Length -eq 0) {
        return ''
    }

    if ($trimmed -match '^(#{1,6}\s|___$|\[!\[|!\[)') {
        return $trimmed
    }

    $lines = $trimmed -split "`n"
    $plainLines = @($lines | ForEach-Object { $_.Trim() } | Where-Object { $_.Length -gt 0 })

    if (-not ($plainLines | Where-Object { $_ -match '^\s*-\s+' -or $_ -match '^\*\*.+?\*\*' })) {
        return Format-Text ($plainLines -join '')
    }

    $result = [System.Collections.Generic.List[string]]::new()
    $currentBullet = $null
    $currentBold = $null

    foreach ($line in $plainLines) {
        $text = $line.Trim()
        if ($text -match '^\s*-\s+') {
            if ($currentBullet -ne $null) {
                $result.Add((Format-Bullet $currentBullet))
            }
            if ($currentBold -ne $null) {
                $boldMatch = [regex]::Match($currentBold, '^(\*\*.+?\*\*)(.*)$')
                $head = $boldMatch.Groups[1].Value
                $tail = $boldMatch.Groups[2].Value.Trim()
                if ($tail.Length -gt 0) {
                    $result.Add($head + "  `n" + (Format-Text $tail))
                } else {
                    $result.Add($head + '  ')
                }
                $currentBold = $null
            }
            $currentBullet = $text
            continue
        }

        if ($currentBullet -ne $null) {
            $currentBullet += $text
            continue
        }

        if ($text -match '^\*\*.+?\*\*') {
            if ($currentBold -ne $null) {
                $boldMatch = [regex]::Match($currentBold, '^(\*\*.+?\*\*)(.*)$')
                $head = $boldMatch.Groups[1].Value
                $tail = $boldMatch.Groups[2].Value.Trim()
                if ($tail.Length -gt 0) {
                    $result.Add($head + "  `n" + (Format-Text $tail))
                } else {
                    $result.Add($head + '  ')
                }
            }
            $currentBold = $text
            continue
        }

        if ($currentBold -ne $null) {
            $currentBold += $text
            continue
        }

        $result.Add((Format-Text $text))
    }

    if ($currentBullet -ne $null) {
        $result.Add((Format-Bullet $currentBullet))
    }

    if ($currentBold -ne $null) {
        $boldMatch = [regex]::Match($currentBold, '^(\*\*.+?\*\*)(.*)$')
        $head = $boldMatch.Groups[1].Value
        $tail = $boldMatch.Groups[2].Value.Trim()
        if ($tail.Length -gt 0) {
            $result.Add($head + "  `n" + (Format-Text $tail))
        } else {
            $result.Add($head + '  ')
        }
    }

    return ($result -join "`n")
}

function Add-TrailingBreakSpaces {
    param([string]$Text)

    $lines = $Text -split "`n", 0, 'SimpleMatch'
    $fixed = foreach ($line in $lines) {
        $clean = $line.TrimEnd()
        if ($clean.Length -eq 0) {
            ''
        } elseif ($clean -match '^(#{1,6}\s|___$|\[!\[|!\[)') {
            $clean
        } else {
            $clean + '  '
        }
    }

    return ($fixed -join "`r`n").TrimEnd("`r", "`n") + "`r`n"
}

$content = Get-Content -LiteralPath $Path -Raw -Encoding UTF8
$content = $content -replace "`r`n", "`n"
$blocks = $content -split "`n`n+"
$formatted = foreach ($block in $blocks) {
    Format-Block $block
}

$output = Add-TrailingBreakSpaces (($formatted -join "`n`n").TrimEnd())
[System.IO.File]::WriteAllText($Path, $output, [System.Text.UTF8Encoding]::new($false))

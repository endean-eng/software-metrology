param(
    [string]$StageEtch = '',
    [switch]$SeamAudit,
    [switch]$AssembleOnly
)

$ErrorActionPreference = 'Stop'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$fence3    = ([string][char]96) * 3

$repoRoot  = Split-Path -Parent $PSScriptRoot
$secDir    = Join-Path $repoRoot 'paper\sections'
$buildDir  = Join-Path $repoRoot 'paper\build'
$distDir   = Join-Path $repoRoot 'dist'
$bibPath   = Join-Path $repoRoot 'sources\references.bib'
$preset    = Join-Path $repoRoot 'paper\preset.json'
$contract  = Join-Path $repoRoot 'paper\etch-contract.md'
$spineMap  = Join-Path $repoRoot 'paper\spine-map.md'
$assembled = Join-Path $buildDir 'software-metrology.md'
$pdfOut    = Join-Path $distDir  'software-metrology.pdf'
$figOut    = Join-Path $distDir  'fig-plant-loops.svg'

foreach ($dir in @($buildDir, $distDir)) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
    }
}

function Get-ProseParagraphs {
    param([string]$RawMarkdown)
    $clean = ($RawMarkdown -replace '(?s)^---\r?\n.*?\r?\n---\r?\n', '').Trim()
    $blocks = $clean -split '(\r?\n){2,}' | Where-Object {
        $b = $_.Trim()
        $b.Length -gt 0 -and
        -not $b.StartsWith('#') -and
        -not $b.StartsWith($fence3) -and
        -not $b.StartsWith('|') -and
        -not $b.StartsWith(':::')
    }
    return @($blocks)
}

$shards = @(Get-ChildItem -Path $secDir -Filter '*.md' | Sort-Object Name)

if ($StageEtch -ne '') {
    $proseShards = @($shards | Where-Object { $_.Name -notlike '99-*' })
    $idx = -1
    for ($i = 0; $i -lt $proseShards.Count; $i++) {
        if ($proseShards[$i].BaseName -like "$StageEtch*") { $idx = $i; break }
    }
    if ($idx -lt 0) { throw "No prose shard matching prefix '$StageEtch' found in $secDir." }

    $targetFile = $proseShards[$idx]
    $targetText = [System.IO.File]::ReadAllText($targetFile.FullName, [System.Text.Encoding]::UTF8).Trim()
    $prevAnchor = '(Start of manuscript -- no preceding shard.)'
    $nextAnchor = '(End of prose sections -- backmatter follows.)'

    if ($idx -gt 0) {
        $prevParas = Get-ProseParagraphs ([System.IO.File]::ReadAllText($proseShards[$idx - 1].FullName, [System.Text.Encoding]::UTF8))
        if ($prevParas.Count -gt 0) { $prevAnchor = "From $($proseShards[$idx - 1].Name):`n`n" + $prevParas[-1].Trim() }
    }
    if ($idx -lt ($proseShards.Count - 1)) {
        $nextParas = Get-ProseParagraphs ([System.IO.File]::ReadAllText($proseShards[$idx + 1].FullName, [System.Text.Encoding]::UTF8))
        if ($nextParas.Count -gt 0) { $nextAnchor = "From $($proseShards[$idx + 1].Name):`n`n" + $nextParas[0].Trim() }
    }

    $contractText = [System.IO.File]::ReadAllText($contract, [System.Text.Encoding]::UTF8).Trim()
    $spineText    = [System.IO.File]::ReadAllText($spineMap, [System.Text.Encoding]::UTF8).Trim()

    $bundleLines = @(
        "# /etch Stage Bundle: $($targetFile.Name)",
        "Edit ONLY the canonical shard at ``paper/sections/$($targetFile.Name)``. Keep entry/exit anchors read-only for transition continuity.",
        "", "---", $contractText, "", "---", $spineText, "", "---",
        "## Read-Only Entry Anchor (Final Paragraph of Preceding Shard)", $prevAnchor, "", "---",
        "## Mutable Target Shard: paper/sections/$($targetFile.Name)", $targetText, "", "---",
        "## Read-Only Exit Anchor (Opening Paragraph of Following Shard)", $nextAnchor
    )
    $stagePath = Join-Path $buildDir "etch-stage-$($targetFile.BaseName).md"
    [System.IO.File]::WriteAllText($stagePath, (($bundleLines -join "`n") + "`n"), $utf8NoBom)
    Write-Host "[STAGE] Wrote /etch context sandwich -> $stagePath"
    exit 0
}

if ($SeamAudit) {
    $proseShards = @($shards | Where-Object { $_.Name -notlike '99-*' })
    $seamLines = @("# Manuscript Seam Audit View (`software-metrology`)", "")
    for ($i = 0; $i -lt ($proseShards.Count - 1); $i++) {
        $currParas = Get-ProseParagraphs ([System.IO.File]::ReadAllText($proseShards[$i].FullName, [System.Text.Encoding]::UTF8))
        $nextRaw   = [System.IO.File]::ReadAllText($proseShards[$i + 1].FullName, [System.Text.Encoding]::UTF8)
        $nextParas = Get-ProseParagraphs $nextRaw
        $headingMatch = [regex]::Match($nextRaw, '(?m)^##\s+.+$')
        $nextHeading  = if ($headingMatch.Success) { $headingMatch.Value.Trim() } else { "(No H2)" }
        $exitPara  = if ($currParas.Count -gt 0) { $currParas[-1].Trim() } else { "(No prose paragraph)" }
        $entryPara = if ($nextParas.Count -gt 0) { $nextParas[0].Trim() } else { "(No prose paragraph)" }

        $seamLines += "## Joint $($i + 1): $($proseShards[$i].Name) -> $($proseShards[$i + 1].Name)"
        $seamLines += "**Exit ($($proseShards[$i].Name)):** $exitPara"
        $seamLines += ""
        $seamLines += "**Entry Heading ($($proseShards[$i + 1].Name)):** ``$nextHeading``"
        $seamLines += ""
        $seamLines += "**Entry Lead ($($proseShards[$i + 1].Name)):** $entryPara"
        $seamLines += ""
        $seamLines += "---"
        $seamLines += ""
    }
    $seamPath = Join-Path $buildDir 'etch-seams.md'
    [System.IO.File]::WriteAllText($seamPath, (($seamLines -join "`n") + "`n"), $utf8NoBom)
    Write-Host "[SEAMS] Wrote cross-shard transition view -> $seamPath"
    exit 0
}

$chunks = New-Object System.Collections.Generic.List[string]
foreach ($s in $shards) {
    $text = [System.IO.File]::ReadAllText($s.FullName, [System.Text.Encoding]::UTF8).TrimEnd()
    $chunks.Add($text)
}
$bibRaw = [System.IO.File]::ReadAllText($bibPath, [System.Text.Encoding]::UTF8).Trim()
$chunks.Add(":::references{format=bibtex}`n$bibRaw`n:::")
$finalMd = ($chunks -join "`n`n") + "`n"
[System.IO.File]::WriteAllText($assembled, $finalMd, $utf8NoBom)
Write-Host "[0/3] Assembled UTF-8 No-BOM manuscript -> $assembled"

if ($AssembleOnly) { exit 0 }

Write-Host "[1/3] Pre-flighting Mermaid diagram (#fig-plant-loops) under --preset whitepaper..."
& postext diagram $assembled --id fig-plant-loops --width page --preset whitepaper --config $preset --resources (Join-Path $repoRoot 'paper\assets') -o $figOut --json
if ($LASTEXITCODE -ne 0) { throw "postext diagram failed with exit code $LASTEXITCODE" }

Write-Host "[2/3] Running Postext citation, cross-ref, index & layout check..."
& postext check $assembled --preset whitepaper --config $preset --resources (Join-Path $repoRoot 'paper\assets') --json
if ($LASTEXITCODE -ne 0) { Write-Warning "postext check exited with code $LASTEXITCODE" }

Write-Host "[3/3] Compiling fail-closed whitepaper PDF..."
& postext pdf $assembled --preset whitepaper --config $preset --resources (Join-Path $repoRoot 'paper\assets') -o $pdfOut --fail-on syntaxError,typeUnsupported
if ($LASTEXITCODE -ne 0) { throw "postext pdf failed with exit code $LASTEXITCODE" }

Write-Host "[DONE] Compiled PDF -> $pdfOut"

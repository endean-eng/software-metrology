param(
    [string]$Filter = '',
    [int]$Limit = 0,
    [switch]$Pilot,
    [switch]$StageBatches,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$repoRoot  = Split-Path -Parent $PSScriptRoot
$stageDir  = Join-Path $repoRoot '.agents\hydration-prompts'
$inboxDir  = Join-Path $repoRoot '.agents\inbox'

foreach ($d in @($stageDir, $inboxDir)) {
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Force -Path $d | Out-Null }
}

if ($Pilot -and $Limit -eq 0 -and $Filter -eq '') {
    $Filter = 'huang2024selfcorrect'
    $Limit  = 1
}

$staticContract = @(
    'TASK: Hydrate a single TOKENME ADR-022 co-located `.skim.txt` extractive surrogate from its pre-extracted plain-text source.',
    '',
    'HARD INVARIANTS (MUST HOLD):',
    '1. Read ONLY the specified extracted text file (and its `.toc.txt` index first if one is listed for >20-page PDFs) plus the target `.skim.txt` stub. Do NOT scan or read other papers in the repository.',
    '2. Mutate ONLY the single target `.skim.txt` file. Keep total length strictly between 35 and 75 lines (<= 700 tokens) using pure ASCII punctuation (straight quotes, regular hyphens, zero em-dashes).',
    '3. PRESERVE Lines 1-3 (`# TOKENME SKIM SIDECAR`, `# PAYLOAD_FILE: ...`, `# PAYLOAD_HASH: ...`) character-for-character at the top of the file! Set `HYDRATION_STATUS: VERIFIED` and DELETE the temporary `EXTRACTED_SOURCE:`, `TOC_INDEX:`, and `AUTO_HEADER_PREVIEW:` stub lines from the finished `.skim.txt` (especially important on `VISIBILITY: PUBLIC` sidecars committed to GitHub so zero `.agents/` paths appear).',
    '4. Populate all five sections concisely and factually:',
    '   - `ONE_LINE_BLURB:` Single bullet <= 160 characters summarizing what the source establishes and its cohort/standard scope.',
    '   - `SECTION_AND_PAGE_MAP:` 4-10 bullets mapping `[PAGE X-Y]` (for PDFs), `[PARA X-Y]` (for DOCX), or `[LX-LY]` (for MD) to major sections, key tables, or normative clauses.',
    '   - `KEY_METRICS_AND_COHORT:` 3-6 bullets with exact sample denominators (`N`), effect sizes, equations, or standard clause rules. Do not extrapolate beyond the study cohort.',
    '   - `VERBATIM_ANCHORS:` 2-4 exact character-for-character quotes (12-35 words each) copied directly from the extracted text, formatted strictly as:',
    '     `- [PAGE N]: "exact verbatim substring from that page"` (or `[PARA N]` / `[LN]` matching the extracted markers). `scripts/verify-skims.py` deterministically checks these substrings against the cited page.',
    '   - `SCOPE_LIMITS_AND_THREATS_TO_VALIDITY:` 2-4 bullets stating methodological caveats, model-vintage boundaries, and what readers/agents must NOT assume from this source.',
    '5. For `VISIBILITY: PRIVATE` working drafts, summarize architectural mechanics faithfully while noting unpublished working-draft status.'
) -join "`n"

$candidates = @()
foreach ($dir in @((Join-Path $repoRoot 'sources\literature'), (Join-Path $repoRoot 'sources\private'))) {
    if (Test-Path $dir) {
        Get-ChildItem -Path $dir -Filter '*.skim.txt' | Sort-Object Name | ForEach-Object {
            $raw = [System.IO.File]::ReadAllText($_.FullName, [System.Text.Encoding]::UTF8)
            $isStub = $raw -match 'HYDRATION_STATUS:\s*STUB_'
            if ($Force -or $isStub) {
                if ($Filter -eq '' -or $_.Name -match [regex]::Escape($Filter)) {
                    $candidates += $_
                }
            }
        }
    }
}

if ($Limit -gt 0 -and $candidates.Count -gt $Limit) {
    $candidates = @($candidates | Select-Object -First $Limit)
}

if ($candidates.Count -eq 0) {
    Write-Host "No matching unhydrated .skim.txt stubs found (use -Force to re-hydrate VERIFIED files)."
    exit 0
}

if ($StageBatches) {
    $batchSize = 3
    $batchNum  = 1
    for ($i = 0; $i -lt $candidates.Count; $i += $batchSize) {
        $slice = @($candidates | Select-Object -Skip $i -First $batchSize)
        $batchHeader = ('## TARGET BATCH {0} (Open a fresh Antigravity chat per batch; run `python .\scripts\verify-skims.py --verified-only` when done)' -f $batchNum)
        $lines = @($staticContract, '', '---', $batchHeader, '')
        foreach ($item in $slice) {
            $relSkim   = $item.FullName.Substring($repoRoot.Length + 1).Replace('\', '/')
            $targetDoc = $item.Name.Substring(0, $item.Name.Length - '.skim.txt'.Length)
            $safeSlug  = ($targetDoc -replace '[^A-Za-z0-9._-]+', '_')
            $relExt    = ".agents/extracted/$safeSlug.extracted.txt"
            $relToc    = ".agents/extracted/$safeSlug.toc.txt"
            $hasToc    = Test-Path (Join-Path $repoRoot $relToc)
            $lines += ('* Target Sidecar: `{0}`' -f $relSkim)
            $lines += ('  - Extracted Text: `{0}`' -f $relExt)
            if ($hasToc) {
                $lines += ('  - Read Large-Doc TOC First: `{0}`' -f $relToc)
            }
        }
        $batchPath = Join-Path $inboxDir ('hydrate-batch-{0:D2}.md' -f $batchNum)
        [System.IO.File]::WriteAllText($batchPath, (($lines -join "`n") + "`n"), $utf8NoBom)
        Write-Host ("  [BATCH] Wrote {0} ({1} sidecars)" -f $batchPath, $slice.Count)
        $batchNum++
    }
    exit 0
}

$agyCmd = Get-Command agy -ErrorAction SilentlyContinue
if (-not $agyCmd) {
    Write-Warning "agy CLI not found on PATH. Falling back to staging 3-file batch briefs in .agents/inbox/ ..."
    & $PSCommandPath -StageBatches -Filter $Filter -Limit $Limit
    exit 0
}

Write-Host ("Hydrating {0} sidecar(s) via isolated cold agy processes ..." -f $candidates.Count)
foreach ($item in $candidates) {
    $relSkim   = $item.FullName.Substring($repoRoot.Length + 1).Replace('\', '/')
    $targetDoc = $item.Name.Substring(0, $item.Name.Length - '.skim.txt'.Length)
    $safeSlug  = ($targetDoc -replace '[^A-Za-z0-9._-]+', '_')
    $relExt    = ".agents/extracted/$safeSlug.extracted.txt"
    $relToc    = ".agents/extracted/$safeSlug.toc.txt"
    $hasToc    = Test-Path (Join-Path $repoRoot $relToc)
    $tocNote   = if ($hasToc) { $relToc } else { "None (document <= 20 pages; read $relExt directly)" }

    $tail = @(
        '',
        '---',
        'ACTIVE SINGLE-DOCUMENT ASSIGNMENT:',
        ("- Target Sidecar to Write: {0}" -f $relSkim),
        ("- Pre-Extracted Source Text: {0}" -f $relExt),
        ("- Large-Doc TOC Index (read FIRST to pick target pages): {0}" -f $tocNote),
        '',
        ('Execute the hydration on `{0}` now, then run `python scripts/verify-skims.py --verified-only` to confirm your verbatim page quotes pass.' -f $relSkim)
    ) -join "`n"

    $fullPrompt = $staticContract + "`n" + $tail
    $promptFile = Join-Path $stageDir "$safeSlug.prompt.md"
    [System.IO.File]::WriteAllText($promptFile, ($fullPrompt + "`n"), $utf8NoBom)

    Write-Host ("`n>>> [SPAWN] {0}" -f $relSkim)
    $shortInstruction = "Read and execute the single-file sidecar hydration brief at .agents/hydration-prompts/$safeSlug.prompt.md. Mutate ONLY $relSkim."
    & agy -p $shortInstruction
}

Write-Host "`nRunning deterministic substring & schema verification ..."
& python (Join-Path $repoRoot 'scripts\verify-skims.py') --verified-only

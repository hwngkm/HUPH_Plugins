# Windows trial of the kits: installer targets into a fake home, Python scripts on Windows Python,
# the Antigravity hook through a PowerShell pipe, and optionally a real Claude Code session that
# loads the plugins with --plugin-dir (nothing is installed into the real Claude or Antigravity).
#   powershell -NoProfile -ExecutionPolicy Bypass -File tools\trial\windows-trial.ps1 [-WithClaude] [-WithScheduledTask]
# Writes trial-out\windows-trial.log next to this script.
param([switch]$WithClaude, [switch]$WithScheduledTask)
$ErrorActionPreference = "Continue"
# pipes from PowerShell to Python in UTF-8, like an agent host would send them
$OutputEncoding = [Text.UTF8Encoding]::new($false)
# and read their UTF-8 output back correctly (PowerShell 5.1 decodes native output with the console code page)
$cp0 = [Console]::OutputEncoding.WebName
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$Out = Join-Path $PSScriptRoot "trial-out"
if (Test-Path $Out) { Remove-Item -Recurse -Force $Out }
New-Item -ItemType Directory -Force -Path $Out | Out-Null
$Log = Join-Path $Out "windows-trial.log"
function L([string]$m) { Add-Content -Path $Log -Value $m -Encoding utf8; Write-Host $m }
$fails = 0
function Check([bool]$ok, [string]$what) { if ($ok) { L "PASS $what" } else { L "FAIL $what"; $script:fails++ } }

L "== environment"
L ("PowerShell " + $PSVersionTable.PSVersion + "; OS " + [Environment]::OSVersion.VersionString)
$Py = $null; $PyPre = @()
if (Get-Command python -ErrorAction SilentlyContinue) { $Py = "python" } elseif (Get-Command py -ErrorAction SilentlyContinue) { $Py = "py"; $PyPre = @("-3") }
if ($Py) { L ("Python: " + (& $Py @PyPre --version 2>&1)) } else { L "Python: not found" }
foreach ($c in "git", "claude", "gh") { $cmd = Get-Command $c -ErrorAction SilentlyContinue; L ("${c}: " + $(if ($cmd) { $cmd.Source } else { "not found" })) }
L ("console code page: " + $cp0)

L "== installer targets into a fake home"
$Inst = Join-Path $Repo "install.ps1"
foreach ($t in "antigravity", "gemini", "agents", "claude", "codex", "cursor", "copilot", "windsurf", "kiro", "cline") {
    $H = Join-Path $Out "home-$t"
    New-Item -ItemType Directory -Force -Path $H | Out-Null
    & powershell -NoProfile -ExecutionPolicy Bypass -File $Inst -Target $t -HomeDir $H *> (Join-Path $Out "install-$t.txt")
    $n = (Get-ChildItem -Path $H -Recurse -Filter SKILL.md -ErrorAction SilentlyContinue | Measure-Object).Count
    Check ($n -eq 60) "install $t into fake home: $n SKILL.md (expect 60)"
}
$hj = Join-Path $Out "home-antigravity\.gemini\config\hooks.json"
Check ((Test-Path $hj) -and ((Get-Content $hj -Raw) -match "vn-house-rules")) "antigravity hook registered in fake home hooks.json"
if (Test-Path $hj) { $b = [IO.File]::ReadAllBytes($hj); Check (-not ($b.Length -ge 3 -and $b[0] -eq 0xEF -and $b[1] -eq 0xBB)) "hooks.json written without BOM" }
& powershell -NoProfile -ExecutionPolicy Bypass -File $Inst -Target remove-hooks -HomeDir (Join-Path $Out "home-antigravity") *> (Join-Path $Out "remove-hooks.txt")
Check (-not ((Get-Content $hj -Raw) -match "vn-house-rules")) "remove-hooks removes the entry"
$real = Join-Path $HOME ".gemini\config\hooks.json"
L ("real ~/.gemini/config/hooks.json untouched by this trial: " + $(if (Test-Path $real) { (Get-Item $real).LastWriteTime } else { "absent" }))

if ($Py) {
    L "== Python scripts on Windows Python"
    $scripts = Get-ChildItem -Path (Join-Path $Repo "plugins") -Recurse -Include *.py | Where-Object { $_.FullName -match "\\(scripts|hooks)\\" }
    $bad = 0
    foreach ($s in $scripts) {
        $null = & $Py @PyPre -c "import ast,sys;ast.parse(open(sys.argv[1],encoding='utf-8').read())" $s.FullName 2>&1
        if ($LASTEXITCODE -ne 0) { L "FAIL parse $($s.Name)"; $bad++; continue }
        if ($s.Name -in @("agy_hooks.py", "check_written.py")) { continue }
        $o = & $Py @PyPre $s.FullName --help 2>&1 | Out-String
        if ($LASTEXITCODE -ne 0) { L "FAIL --help $($s.Name): $(($o -split "`n" | Select-Object -Last 2) -join ' ')"; $bad++ }
    }
    Check ($bad -eq 0) "$($scripts.Count) scripts parse and --help on Windows Python ($bad failures)"
    $hyg = Get-ChildItem -Path (Join-Path $Repo "plugins") -Recurse -Filter check_ai_chars.py | Select-Object -First 1
    $bm = Join-Path $Out "bad.md"; [IO.File]::WriteAllText($bm, "Kết quả rất tốt " + [char]0x2014 + " xem tiếp " + [char]0x2192 + "`n", (New-Object Text.UTF8Encoding $false))
    $o = & $Py @PyPre $hyg.FullName $bm 2>&1 | Out-String; $rc = $LASTEXITCODE
    Check ($rc -eq 1 -and $o -notmatch "UnicodeEncodeError") "check_ai_chars on Vietnamese text in the Windows console (exit $rc)"
    $vr = Get-ChildItem -Path (Join-Path $Repo "plugins") -Recurse -Filter verify_refs.py | Select-Object -First 1
    $rf = Join-Path $Out "refs.txt"
    [IO.File]::WriteAllText($rf, "Wakefield và cộng sự. Lancet. 1998. doi:10.1016/S0140-6736(97)11096-0`nPage MJ, et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. BMJ. 2021. doi:10.1136/bmj.n71`n", (New-Object Text.UTF8Encoding $false))
    $o = & $Py @PyPre $vr.FullName $rf 2>&1 | Out-String; $rc = $LASTEXITCODE
    Add-Content -Path (Join-Path $Out "verify_refs.txt") -Value $o -Encoding utf8
    Check ($rc -eq 1 -and $o -match "RETRACTION" -and $o -notmatch "Traceback") "verify_refs on Windows: retraction shown, exit $rc"
    L "== Antigravity hook through a PowerShell pipe"
    $hook = Get-ChildItem -Path (Join-Path $Repo "plugins") -Recurse -Filter agy_hooks.py | Select-Object -First 1
    $payload = '{"toolCall":{"name":"write_file","args":{"Path":"C:\\tmp\\bao-cao.md","Content":"Kết quả ' + [char]0x2014 + ' tốt"}}}'
    $o = $payload | & $Py @PyPre $hook.FullName pre 2>&1 | Out-String
    Check ($o -match '"deny"') "hook denies an em dash sent through a PowerShell pipe (got: $($o.Trim()))"
    $o = '{"toolCall":{"name":"write_file","args":{"Path":"C:\\tmp\\a.md","Content":"Kết quả tốt."}}}' | & $Py @PyPre $hook.FullName pre 2>&1 | Out-String
    Check ($o -match '"allow"') "hook allows clean Vietnamese text (got: $($o.Trim()))"
}

if ($WithClaude -and (Get-Command claude -ErrorAction SilentlyContinue)) {
    L "== real Claude Code sessions with --plugin-dir (nothing installed)"
    $dirs = @(); foreach ($k in Get-ChildItem -Directory (Join-Path $Repo "plugins")) { $dirs += @("--plugin-dir", $k.FullName) }
    $cases = @(
        @{ id = "refs"; want = "claim-verification"; prompt = "Kiểm tra giúp mình các tài liệu tham khảo trong file ${rf}: có thật không, có bài nào bị rút không." },
        @{ id = "sample"; want = "sample-size-calculation"; prompt = "Tính cỡ mẫu cho nghiên cứu cắt ngang KAP sốt xuất huyết ở một phường, chưa có nghiên cứu trước. Chỉ cần công thức và con số." }
    )
    foreach ($c in $cases) {
        $f = Join-Path $Out "claude-$($c.id).jsonl"
        # PowerShell 5.1 "*>" writes UTF-16; keep the stream as UTF-8 so it can be searched
        & claude -p $c.prompt @dirs --output-format stream-json --verbose --max-turns 8 --allowedTools "Skill" "Read" "Bash(python:*)" "Bash(py:*)" "PowerShell(python:*)" "PowerShell(py:*)" 2>&1 | ForEach-Object { "$_" } | Set-Content -Path $f -Encoding utf8
        $txt = [string](Get-Content $f -Raw -Encoding utf8 -ErrorAction SilentlyContinue)
        if ($txt -match '"result":"(Failed to authenticate[^"]*|Not logged in[^"]*|Invalid API key[^"]*)"') { Check $false "claude -p '$($c.id)': $($Matches[1]) (run claude and /login, then try again)"; continue }
        $used = @([regex]::Matches($txt, '"name":"Skill","input":\{"skill":"([^"]+)"') | ForEach-Object { $_.Groups[1].Value })
        Check (@($used | Where-Object { $_ -match $c.want }).Count -gt 0) "claude -p '$($c.id)' invoked $($c.want) (skills used: $($used -join ', '))"
    }
} elseif ($WithClaude) { L "SKIP claude not found" }

if ($WithScheduledTask) {
    L "== Scheduled Task register and remove (real system, removed at the end)"
    $tn = "vn-agent-kits-trial-$(Get-Random)"
    $a = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -Command exit 0"
    Register-ScheduledTask -TaskName $tn -Action $a -Trigger (New-ScheduledTaskTrigger -Daily -At 9:17am) -Force | Out-Null
    Check ([bool](Get-ScheduledTask -TaskName $tn -ErrorAction SilentlyContinue)) "Scheduled Task can be registered"
    Unregister-ScheduledTask -TaskName $tn -Confirm:$false
    Check (-not (Get-ScheduledTask -TaskName $tn -ErrorAction SilentlyContinue)) "Scheduled Task removed"
}

L "== result: $fails failure(s). Log: $Log"
exit $fails

# Install the kits for one agent client.
#   .\install.ps1 -Target antigravity|gemini|agents|claude|codex|cursor|copilot|windsurf|kiro|cline|all|remove-hooks
#                 [-Kits research-methods-kit,vn-research-design-kit] [-InstallDeps] [-InstallPlaywrightBrowser] [-SessionRules]
#   .\install.ps1 -Target update -Then antigravity        (git pull this clone, then install again)
#   .\install.ps1 -Target auto-update -Then antigravity   (daily Scheduled Task; -Then off removes it)
#   .\install.ps1 -Target codex -HomeDir C:\temp\fakehome   (install into another folder, for tests)
# all = antigravity + agents. Skill-only targets copy skills\<name>\ into the client's user skills folder.
param(
    [ValidateSet("antigravity", "gemini", "agents", "claude", "codex", "cursor", "copilot", "windsurf", "kiro", "cline", "all", "remove-hooks", "update", "auto-update")][string]$Target = "antigravity",
    [string]$Then = "",
    [string]$HomeDir = $HOME,
    [string[]]$Kits = @("ai-leadership-governance-kit", "architecture-design-kit", "eng-product-kit", "research-methods-kit", "vn-research-design-kit"),
    [switch]$InstallDeps,
    [switch]$InstallPlaywrightBrowser,
    [switch]$SessionRules
)
$ErrorActionPreference = "Stop"
# -HomeDir installs into another folder (tests); Python helpers read it from USERPROFILE and HOME
if ($HomeDir -ne $HOME) { $env:USERPROFILE = $HomeDir; $env:HOME = $HomeDir }
# -File (Scheduled Task) passes "a,b" as one string: split it
$Kits = @($Kits | ForEach-Object { $_ -split "," } | Where-Object { $_ })
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Unpacked = Join-Path $Root "plugins"; if (-not (Test-Path $Unpacked)) { $Unpacked = Join-Path $Root "unpacked" }
if (-not (Test-Path $Unpacked)) { throw "Missing 'unpacked' folder at $Unpacked" }
foreach ($k in $Kits) { if (-not (Test-Path (Join-Path $Unpacked $k))) { throw "Unknown kit $k" } }
$Py = $null; $PyPre = @()
if (Get-Command python -ErrorAction SilentlyContinue) { $Py = "python" } elseif (Get-Command py -ErrorAction SilentlyContinue) { $Py = "py"; $PyPre = @("-3") }
$PyCmd = (@($Py) + $PyPre) -join " "
if (-not $Py) { Write-Warning "Python 3 not found on PATH: the Antigravity hook and the scripts need it." }
$HookInstaller = Join-Path $HomeDir ".gemini\config\plugins\vn-research-design-kit\hooks\agy_install_hooks.py"

function Copy-Kits([string]$Dest, [string]$Label) {
    New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    foreach ($k in $Kits) {
        $dst = Join-Path $Dest $k
        if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
        Copy-Item -Recurse -Force (Join-Path $Unpacked $k) $dst
        Write-Host "[$Label] $k -> $dst"
    }
}
function Copy-Skills([string]$Dest, [string]$Label) {
    New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    foreach ($k in $Kits) {
        Get-ChildItem (Join-Path (Join-Path $Unpacked $k) "skills") -Directory | ForEach-Object {
            $dst = Join-Path $Dest $_.Name
            if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
            Copy-Item -Recurse -Force $_.FullName $dst
        }
        Write-Host "[$Label] skills of $k -> $Dest"
    }
    Write-Host "[$Label] Skills carry no hooks: add AGENTS.md (house rules) to the project or the client's global rules."
}

if ($Target -in @("update", "auto-update")) {
    if (-not (Test-Path (Join-Path $Root ".git"))) { throw "$Target needs a git clone of the repo, not the zip" }
    if (-not $Then) { throw "Give -Then TARGET (for example -Then antigravity)" }
    $Self = Join-Path $Root "install.ps1"
    if ($Target -eq "update") {
        git -C $Root pull --ff-only -q
        & $Self -Target $Then -Kits $Kits
        exit 0
    }
    $TaskName = "vn-agent-kits-auto-update"
    if ($Then -eq "off") { Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue; Write-Host "Auto-update removed."; exit 0 }
    $KitArg = ($Kits -join ",")
    $Action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$Self`" -Target update -Then $Then -Kits $KitArg"
    $Trigger = New-ScheduledTaskTrigger -Daily -At 9:17am
    Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Force | Out-Null
    Write-Host "Auto-update: daily at 09:17 runs: install.ps1 -Target update -Then $Then"
    exit 0
}
switch ($Target) {
    "remove-hooks" {
        if ($Py -and (Test-Path $HookInstaller)) { & $Py @PyPre $HookInstaller uninstall } else { Write-Warning "Nothing to remove or Python not found." }
        exit 0
    }
    { $_ -in @("antigravity", "all") } {
        Copy-Kits (Join-Path $HomeDir ".gemini\config\plugins") "Antigravity"
        # Antigravity IDE does not run hooks packaged in a plugin: register the house-rule hook globally
        if ($Py -and ($Kits -contains "vn-research-design-kit")) {
            $extra = @(); if ($SessionRules) { $extra = @("--session") }
            & $Py @PyPre $HookInstaller install --python $PyCmd @extra
        }
        Write-Host "Reload the Antigravity window (Ctrl+Shift+P, Developer: Reload Window) and start a new conversation."
        if ($Target -eq "all") { Copy-Skills (Join-Path $HomeDir ".agents\skills") "Agent Skills" }
    }
    "gemini"   { Copy-Kits (Join-Path $HomeDir ".gemini\extensions") "Gemini CLI"; Write-Host "Check with: gemini extensions list" }
    "agents"   { Copy-Skills (Join-Path $HomeDir ".agents\skills") "Agent Skills" }
    "claude"   { Copy-Skills (Join-Path $HomeDir ".claude\skills") "Claude Code"; Write-Host "Prefer the .plugin files: they also carry the hooks." }
    "codex"    { Copy-Skills (Join-Path $HomeDir ".codex\skills") "Codex" }
    "cursor"   { Copy-Skills (Join-Path $HomeDir ".cursor\skills") "Cursor" }
    "copilot"  { Copy-Skills (Join-Path $HomeDir ".copilot\skills") "Copilot" }
    "windsurf" { Copy-Skills (Join-Path $HomeDir ".codeium\windsurf\skills") "Windsurf" }
    "kiro"     { Copy-Skills (Join-Path $HomeDir ".kiro\skills") "Kiro" }
    "cline"    { Copy-Skills (Join-Path $HomeDir ".cline\skills") "Cline" }
}
if ($InstallDeps) {
    & $Py @PyPre -m pip install --user -r (Join-Path $Root "requirements.txt")
    if ($InstallPlaywrightBrowser) { & $Py @PyPre -m playwright install chromium }
}
Write-Host "Done."

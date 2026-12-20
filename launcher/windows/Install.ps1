#Requires -Version 5.1
$ErrorActionPreference = 'Stop'

if ($env:OS -ne 'Windows_NT') { throw 'This installer runs on Windows.' }
if (!(Get-AppxPackage -Name OpenAI.Codex)) { throw 'Install the Codex desktop app from Microsoft Store first.' }
$node = Get-Command node.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if (!$node) { throw 'Install Node.js 24 LTS first.' }
$nodeMajor = & $node.Source -p "process.versions.node.split('.')[0]"
if ($LASTEXITCODE -ne 0 -or $nodeMajor -ne '24') { throw 'Use Node.js 24 LTS to install and run this shortcut.' }

$codexRoot = $env:CODEX_HOME
if ([string]::IsNullOrWhiteSpace($codexRoot)) {
    $codexRoot = Join-Path $env:USERPROFILE '.codex'
}
$switcher = @(
    (Join-Path $codexRoot 'skills\codex-theme-switcher\scripts\switch-theme.ts')
    (Join-Path $env:USERPROFILE '.agents\skills\codex-theme-switcher\scripts\switch-theme.ts')
) | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
if (!$switcher) {
    throw 'Install the CodexThemes switcher first. See the Windows instructions in the repository README.'
}

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$themeHome = $env:CODEX_THEMES_HOME
if ([string]::IsNullOrWhiteSpace($themeHome)) {
    $themeHome = Join-Path $env:USERPROFILE '.codexthemes'
}
$themeHome = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($themeHome.Trim())
$themeDirectory = Join-Path $themeHome 'themes\noir-signal-grid'
$launcherDirectory = Join-Path $themeHome 'launchers\noir-signal-grid'
$launcherPath = Join-Path $launcherDirectory 'Start-NoirSignalGrid.ps1'
$iconPath = Join-Path $launcherDirectory 'NoirSignalGrid.ico'
$desktop = [Environment]::GetFolderPath('DesktopDirectory')
$shortcutPath = Join-Path $desktop 'Codex 赛博朋克.lnk'
$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut($shortcutPath)
$quotedLauncher = '"' + $launcherPath + '"'
if ((Test-Path -LiteralPath $shortcutPath) -and $link.Arguments.IndexOf($quotedLauncher, [StringComparison]::OrdinalIgnoreCase) -lt 0) {
    throw "A different shortcut already uses this name: $shortcutPath"
}

$manifestPath = Join-Path $themeDirectory 'theme.json'
if (Test-Path -LiteralPath $manifestPath -PathType Leaf) {
    $manifest = Get-Content -Raw -LiteralPath $manifestPath -Encoding UTF8 | ConvertFrom-Json
    if ($manifest.id -ne 'noir-signal-grid' -or !(Test-Path -LiteralPath (Join-Path $themeDirectory $manifest.css) -PathType Leaf)) {
        throw "The existing theme installation is incomplete: $themeDirectory"
    }
} else {
    New-Item -ItemType Directory -Path $themeDirectory -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path $repo 'theme.css') -Destination $themeDirectory
    Copy-Item -LiteralPath (Join-Path $repo 'theme.json') -Destination $themeDirectory
}

# The project icon is a 128×128 PNG. Windows ICO supports an embedded PNG.
$png = [IO.File]::ReadAllBytes((Join-Path $repo 'assets\launcher.png'))
if ($png.Length -lt 24 -or [BitConverter]::ToString($png, 16, 8) -ne '00-00-00-80-00-00-00-80') {
    throw 'Expected the 128×128 launcher icon in assets\launcher.png.'
}
New-Item -ItemType Directory -Path $launcherDirectory -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Start-NoirSignalGrid.ps1') -Destination $launcherPath
$icon = [IO.BinaryWriter]::new([IO.File]::Create($iconPath))
try {
    $header = [byte[]](0, 0, 1, 0, 1, 0, 128, 128, 0, 0, 1, 0, 32, 0)
    $icon.Write($header)
    $icon.Write([uint32]$png.Length)
    $icon.Write([uint32]22)
    $icon.Write($png)
} finally {
    $icon.Dispose()
}

$link.TargetPath = Join-Path $PSHOME 'powershell.exe'
if (!(Test-Path -LiteralPath $link.TargetPath -PathType Leaf)) {
    $link.TargetPath = (Get-Command powershell.exe -CommandType Application | Select-Object -First 1).Source
}
$link.Arguments = '-NoLogo -NoProfile -NonInteractive -WindowStyle Hidden -File ' + $quotedLauncher
$link.WorkingDirectory = $launcherDirectory
$link.IconLocation = "$iconPath,0"
$link.Description = 'Launch Codex with the Noir Signal Grid theme'
$link.WindowStyle = 7
$link.Save()
Write-Output "Created shortcut: $shortcutPath"

#Requires -Version 5.1
param(
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '..\build'),
    [string]$CacheDirectory = (Join-Path $PSScriptRoot '..\build\windows-inputs')
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$manifest = Get-Content -Raw -LiteralPath (Join-Path $repo 'theme.json') -Encoding UTF8 | ConvertFrom-Json
$nodeVersion = 'v24.24.0'
$switcherRevision = '9363d5d431e2393120a523226770e21ca2c70a2c'
$output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
$cache = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($CacheDirectory)
$filename = "Noir-Signal-Grid-Launcher-$($manifest.version)-Windows.zip"
$asset = Join-Path $output $filename
if (Test-Path -LiteralPath $asset) { throw "Archive already exists: $asset" }
New-Item -ItemType Directory -Path $output,$cache -Force | Out-Null

function Get-VerifiedWindowsInput([string]$name, [string]$url, [string]$sha256) {
    $file = Join-Path $cache $name
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) {
        $download = $file + '.partial'
        & curl.exe --fail --silent --show-error --location --retry 2 --max-time 180 --output $download $url
        if ($LASTEXITCODE -ne 0) { throw "Download failed: $url" }
        if ((Get-FileHash -LiteralPath $download -Algorithm SHA256).Hash -ne $sha256) {
            throw "SHA-256 mismatch: $download"
        }
        Move-Item -LiteralPath $download -Destination $file
    }
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $sha256) {
        throw "SHA-256 mismatch: $file"
    }
    $file
}

$nodeDist = "https://nodejs.org/dist/$nodeVersion"
$nodeBins = @{
    'x64'   = Get-VerifiedWindowsInput 'node-x64.exe' "$nodeDist/win-x64/node.exe" '48d1892809ac34d21aed7b21b3fbf6d6a4273b34a6637215e02f2d8fcefcb38e'
    'arm64' = Get-VerifiedWindowsInput 'node-arm64.exe' "$nodeDist/win-arm64/node.exe" 'd195496fd982b3eb399836039a4e94a110c887aa500d33ac3e4c0a4f347de096'
}
$nodeLicense = Get-VerifiedWindowsInput 'Node-LICENSE' "https://raw.githubusercontent.com/nodejs/node/$nodeVersion/LICENSE" '0d3371e921ea91519c5fb046f169eb2fb3ac3a9cee53d06a7e87604425dc491b'
$switcherZip = Get-VerifiedWindowsInput 'codexthemes-switcher.zip' "https://codeload.github.com/codexthemes/skills/zip/$switcherRevision" 'f7b45022a7b58cbb3c89207344f1e74eba6f8d6931470fced4561c2e30114592'

$stage = Join-Path $cache ('stage-' + [Guid]::NewGuid().ToString('N'))
$package = Join-Path $stage 'Noir-Signal-Grid-Windows'
$packageScripts = Join-Path $package 'launcher\windows'
$packageAssets = Join-Path $package 'assets'
$runtime = Join-Path $package 'runtime'
$switcherBundle = Join-Path $runtime 'codexthemes'
try {
    New-Item -ItemType Directory -Path $packageScripts,$packageAssets,$switcherBundle | Out-Null
    Copy-Item -LiteralPath (Join-Path $repo 'theme.json'),(Join-Path $repo 'theme.css') -Destination $package
    Copy-Item -LiteralPath (Join-Path $repo 'assets\launcher.png') -Destination $packageAssets
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Install.ps1'),(Join-Path $PSScriptRoot 'Start-NoirSignalGrid.ps1') -Destination $packageScripts
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Install.cmd') -Destination $package
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Package-README.txt') -Destination (Join-Path $package 'README.txt')
    Copy-Item -LiteralPath $nodeLicense -Destination (Join-Path $runtime 'Node-LICENSE.txt')
    foreach ($architecture in @('x64','arm64')) {
        $nodeDirectory = Join-Path $runtime "win-$architecture"
        New-Item -ItemType Directory -Path $nodeDirectory | Out-Null
        Copy-Item -LiteralPath $nodeBins[$architecture] -Destination (Join-Path $nodeDirectory 'node.exe')
    }
    $upstream = [IO.Compression.ZipFile]::OpenRead($switcherZip)
    try {
        $upstreamPaths = @(
            'LICENSE', 'NOTICE',
            'skills/codex-theme-switcher/scripts/paths.ts',
            'skills/codex-theme-switcher/scripts/readability.ts',
            'skills/codex-theme-switcher/scripts/switch-theme.ts'
        )
        foreach ($relativePath in $upstreamPaths) {
            $entry = $upstream.GetEntry("skills-$switcherRevision/$relativePath")
            if (!$entry) { throw "Missing CodexThemes file: $relativePath" }
            $destination = Join-Path $switcherBundle ([IO.Path]::GetFileName($relativePath))
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $destination)
        }
    } finally {
        $upstream.Dispose()
    }
    $notice = "CodexThemes switcher, unmodified sources.`r`nhttps://github.com/codexthemes/skills/tree/$switcherRevision/skills/codex-theme-switcher`r`n"
    [IO.File]::WriteAllText((Join-Path $switcherBundle 'UPSTREAM.txt'), $notice)
    $notice = "Node.js $nodeVersion official standalone Windows binaries.`r`n$nodeDist/`r`n"
    [IO.File]::WriteAllText((Join-Path $runtime 'Node-UPSTREAM.txt'), $notice)
    $tempZip = Join-Path $stage $filename
    [IO.Compression.ZipFile]::CreateFromDirectory($package, $tempZip, [IO.Compression.CompressionLevel]::Optimal, $true)
    Move-Item -LiteralPath $tempZip -Destination $asset
} finally {
    $resolvedStage = [IO.Path]::GetFullPath($stage)
    $cachePrefix = [IO.Path]::GetFullPath($cache).TrimEnd('\','/') + [IO.Path]::DirectorySeparatorChar
    if ($resolvedStage.StartsWith($cachePrefix, [StringComparison]::OrdinalIgnoreCase) -and
        (Test-Path -LiteralPath $resolvedStage -PathType Container)) {
        Remove-Item -LiteralPath $resolvedStage -Recurse -Force
    }
}

Get-FileHash -LiteralPath $asset -Algorithm SHA256

#Requires -Version 5.1
$ErrorActionPreference = 'Stop'

$themeId = 'noir-signal-grid'
$launcherTitle = 'Codex 赛博朋克'
$launcherLock = [Threading.Mutex]::new($false, 'Local\Codex.NoirSignalGrid.Launcher')
$hasLock = $false
$env:CODEX_THEMES_HOME = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)

function Invoke-NoirThemeSwitcher {
    $json = & $nodePath --experimental-transform-types --disable-warning=ExperimentalWarning $switcherPath @args
    if ($LASTEXITCODE -ne 0) {
        throw "主题切换器退出，错误代码 $LASTEXITCODE。"
    }
    ($json -join [Environment]::NewLine) | ConvertFrom-Json
}

function Show-NoirLauncherMessage([string]$message, [int]$icon) {
    $shell = New-Object -ComObject WScript.Shell
    [void]$shell.Popup($message, 20, $launcherTitle, $icon)
}

function Focus-NoirCodexWindow {
    $desktop = Get-Process -Name ChatGPT -ErrorAction SilentlyContinue |
        Where-Object { $_.MainWindowHandle -ne 0 -and $_.Path -like '*\OpenAI.Codex_*\app\ChatGPT.exe' } |
        Select-Object -First 1
    if ($desktop) {
        $shell = New-Object -ComObject WScript.Shell
        [void]$shell.AppActivate([int]$desktop.Id)
    }
}

try {
    try {
        $hasLock = $launcherLock.WaitOne(0)
    } catch [Threading.AbandonedMutexException] {
        $hasLock = $true
    }
    if (!$hasLock) { return }

    $launcherRuntime = Join-Path $PSScriptRoot 'runtime'
    if (Test-Path -LiteralPath $launcherRuntime -PathType Container) {
        $nodePath = Join-Path $launcherRuntime 'node.exe'
        $switcherPath = Join-Path $launcherRuntime 'codexthemes\switch-theme.ts'
        if (!(Test-Path -LiteralPath $nodePath -PathType Leaf) -or !(Test-Path -LiteralPath $switcherPath -PathType Leaf)) {
            throw '启动器的运行时文件不完整。请重新运行 Install.cmd。'
        }
    } else {
        $nodePath = (Get-Command node.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
        if (!$nodePath -or (& $nodePath -p "process.versions.node.split('.')[0]") -ne '24') {
            throw '请安装 Node.js 24 LTS，并确认 PowerShell 能找到它。'
        }
        $codexRoot = $env:CODEX_HOME
        if ([string]::IsNullOrWhiteSpace($codexRoot)) {
            $codexRoot = Join-Path $env:USERPROFILE '.codex'
        }
        $switcherPath = @(
            (Join-Path $codexRoot 'skills\codex-theme-switcher\scripts\switch-theme.ts')
            (Join-Path $env:USERPROFILE '.agents\skills\codex-theme-switcher\scripts\switch-theme.ts')
        ) | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
        if (!$switcherPath) {
            throw '找不到已安装的 CodexThemes 主题切换器。'
        }
    }

    $status = Invoke-NoirThemeSwitcher status
    if ($status.status -eq 'active' -and $status.themeId -eq $themeId) {
        Focus-NoirCodexWindow
        return
    }

    if ($status.debugEndpoint) {
        Invoke-NoirThemeSwitcher apply $themeId | Out-Null
    } else {
        if (Get-Process -Name ChatGPT -ErrorAction SilentlyContinue) {
            Show-NoirLauncherMessage '请先完全退出已打开的 Codex 或 ChatGPT 桌面应用，再双击这个快捷方式。' 64
            return
        }

        $package = Get-AppxPackage -Name OpenAI.Codex | Sort-Object -Property Version -Descending | Select-Object -First 1
        if (!$package -or !$package.InstallLocation) {
            throw '找不到 Microsoft Store 版 Codex。'
        }
        $appPath = Join-Path $package.InstallLocation 'app\ChatGPT.exe'
        $launch = Invoke-NoirThemeSwitcher apply $themeId --launch --app $appPath
        if ($launch.status -eq 'scheduled') {
            $timeout = [Diagnostics.Stopwatch]::StartNew()
            do {
                Start-Sleep -Seconds 1
                $log = Get-Item -LiteralPath $launch.logPath -ErrorAction SilentlyContinue
            } until (($log -and $log.Length -gt 0) -or $timeout.Elapsed.TotalSeconds -ge 85)
        }
    }

    $status = Invoke-NoirThemeSwitcher status
    if ($status.status -ne 'active' -or $status.themeId -ne $themeId) {
        throw "赛博朋克主题未能加载。主题切换器日志位于 $($status.launchLog)"
    }
    Focus-NoirCodexWindow
} catch {
    Show-NoirLauncherMessage $_.Exception.Message 48
    exit 1
} finally {
    if ($hasLock) { $launcherLock.ReleaseMutex() }
    $launcherLock.Dispose()
}

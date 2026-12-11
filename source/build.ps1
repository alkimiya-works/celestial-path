param(
    [string]$Zig = '',
    [string]$BuildRoot = '',
    [string]$CacheRoot = ''
)
# Builds Celestial Path PoC #1 ASI, runs native selftest and non-game LoadProbe.
# Outputs:
#   <project>\build\poc1\install   CelestialPath.asi, CelestialPath.ini, POC1_TEST_GUIDE.txt
#   <project>\build\poc1\test      CelestialPathSelfTest.exe, LoadProbe.exe (never installed)
# Never touches game or DMM folders.
$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot
$project = Split-Path $src -Parent
if (-not $Zig) {
    if ($env:ZIG_EXE -and (Test-Path -LiteralPath $env:ZIG_EXE -PathType Leaf)) {
        $Zig = $env:ZIG_EXE
    } elseif (Get-Command zig -ErrorAction SilentlyContinue) {
        $Zig = (Get-Command zig).Source
    } else {
        $Zig = Join-Path $env:USERPROFILE 'Documents\Codex\2026-11-13\new-chat\work\treasure-lantern\build-deps\ziglang\zig.exe'
    }
}
if (-not (Test-Path -LiteralPath $Zig -PathType Leaf)) { throw "zig.exe not found at $Zig (set -Zig or ZIG_EXE)" }
if (-not $BuildRoot) { $BuildRoot = Join-Path $project 'build\poc1' }
if (-not $CacheRoot) { $CacheRoot = Join-Path $project 'build\cache' }
$env:ZIG_GLOBAL_CACHE_DIR = Join-Path $CacheRoot 'global'
$env:ZIG_LOCAL_CACHE_DIR = Join-Path $CacheRoot 'local'
$install = Join-Path $BuildRoot 'install'
$test = Join-Path $BuildRoot 'test'
New-Item -ItemType Directory -Path $install, $test -Force | Out-Null

function Invoke-Native([string]$What, [string]$Exe, [string[]]$Arguments) {
    $saved = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $output = & $Exe @Arguments 2>&1 | ForEach-Object { "$_" }
    $code = $LASTEXITCODE
    $ErrorActionPreference = $saved
    if ($output) { $output | ForEach-Object { Write-Output "  $_" } }
    if ($code -ne 0) { throw "$What failed (exit $code)." }
}

$vendor = Join-Path $src 'third_party\minhook'
$includes = @('-I', (Join-Path $vendor 'include'), '-I', (Join-Path $vendor 'src'), '-I', $src)
$common = @('cc', '-target', 'x86_64-windows-gnu', '-std=c11', '-O2', '-fno-optimize-sibling-calls') + $includes +
          @('-lkernel32', '-lbcrypt', '-luser32')
$hookSources = @(
    (Join-Path $vendor 'src\buffer.c'),
    (Join-Path $vendor 'src\hook.c'),
    (Join-Path $vendor 'src\trampoline.c'),
    (Join-Path $vendor 'src\hde\hde64.c')
)
$strict = @('-Wall', '-Wextra', '-Werror', '-Wno-unused-function')
$warnObject = Join-Path $test 'warncheck.o'

Invoke-Native 'Warning check (CelestialPath.c)' $Zig (@('cc', '-target', 'x86_64-windows-gnu', '-std=c11', '-c', '-o', $warnObject) + $strict + $includes + @((Join-Path $src 'CelestialPath.c')))
Invoke-Native 'Warning check (selftest.c)' $Zig (@('cc', '-target', 'x86_64-windows-gnu', '-std=c11', '-c', '-o', $warnObject) + $strict + $includes + @((Join-Path $src 'selftest.c')))

$asi = Join-Path $install 'CelestialPath.asi'
Invoke-Native 'ASI compilation' $Zig ($common + @('-shared', (Join-Path $src 'CelestialPath.c')) + $hookSources + @('-o', $asi))

$selftest = Join-Path $test 'CelestialPathSelfTest.exe'
Invoke-Native 'Selftest compilation' $Zig ($common + @((Join-Path $src 'selftest.c')) + $hookSources + @('-o', $selftest))
Invoke-Native 'Native selftest' $selftest @()

$probe = Join-Path $test 'LoadProbe.exe'
Invoke-Native 'LoadProbe compilation' $Zig @('cc', '-target', 'x86_64-windows-gnu', '-std=c11', '-O2', (Join-Path $src 'load_probe.c'), '-o', $probe)
Invoke-Native 'LoadProbe (must stay inactive outside CrimsonDesert.exe)' $probe @($asi)

Copy-Item -LiteralPath (Join-Path $src 'CelestialPath.ini') -Destination (Join-Path $install 'CelestialPath.ini') -Force
Copy-Item -LiteralPath (Join-Path $src 'POC1_TEST_GUIDE.txt') -Destination (Join-Path $install 'POC1_TEST_GUIDE.txt') -Force
Remove-Item -LiteralPath (Join-Path $install 'CelestialPath.lib'), (Join-Path $install 'CelestialPath.pdb'), $warnObject -ErrorAction SilentlyContinue

Get-ChildItem -LiteralPath $install -File | Get-FileHash -Algorithm SHA256 | ForEach-Object {
    "SHA256 $($_.Hash)  $(Split-Path $_.Path -Leaf)"
}
Write-Output 'POC1_BUILD_SELFTEST_PROBE_PASSED'

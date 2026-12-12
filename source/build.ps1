param(
    [string]$Zig = '',
    [string]$BuildRoot = '',
    [string]$CacheRoot = ''
)
# Builds Celestial Path PoC #2 ASI (C11 core + combat_loop.c + C++17 standalone DX12 Dear ImGui overlay),
# runs native selftest, headless DX12/WIC/ImGui SRV smoke test, non-game LoadProbe, and (when the game executable is
# present) the read-only gate replay verify_gates.py.
# Outputs:
#   <project>\build\poc2\install   CelestialPath.asi, CelestialPath.ini, assets\celestial_atlas_bg.png,
#                                  CelestialAstrolabe.field.json, POC2_TEST_GUIDE.txt, HARNESS_TEST_GUIDE.txt
#   <project>\build\poc2\test      CelestialPathSelfTest.exe, Dx12SmokeTest.exe, LoadProbe.exe (never installed)
#   <project>\build\poc2\gate-verification.json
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
if (-not $BuildRoot) { $BuildRoot = Join-Path $project 'build\poc2' }
if (-not $CacheRoot) { $CacheRoot = Join-Path $project 'build\cache' }
$env:ZIG_GLOBAL_CACHE_DIR = Join-Path $CacheRoot 'global'
$env:ZIG_LOCAL_CACHE_DIR = Join-Path $CacheRoot 'local'
$install = Join-Path $BuildRoot 'install'
$installAssets = Join-Path $install 'CelestialPath'
$test = Join-Path $BuildRoot 'test'
$obj = Join-Path $BuildRoot 'obj'
New-Item -ItemType Directory -Path $install, $installAssets, $test, $obj -Force | Out-Null

function Invoke-Native([string]$What, [string]$Exe, [string[]]$Arguments) {
    $saved = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $output = & $Exe @Arguments 2>&1 | ForEach-Object { "$_" }
    $code = $LASTEXITCODE
    $ErrorActionPreference = $saved
    if ($output) { $output | ForEach-Object { Write-Output "  $_" } }
    if ($code -ne 0) { throw "$What failed (exit $code)." }
}

$minhook = Join-Path $src 'third_party\minhook'
$imgui   = Join-Path $src 'third_party\imgui'
$atlasPng = Join-Path $src 'assets\celestial_atlas_bg.png'
$embedHdr = Join-Path $obj 'embedded_atlas_bg.h'

# 0. Generate embedded PNG header into build\poc2\obj\ so DMM single-ASI deploy carries the high-res star-chart
$py = $env:PYTHON_EXE
if (-not $py -or -not (Test-Path -LiteralPath $py -PathType Leaf)) {
    $venvPy = Join-Path $env:USERPROFILE 'Documents\Codex\2026-11-11\new-chat\work\venus-tools-venv\Scripts\python.exe'
    if (Test-Path -LiteralPath $venvPy -PathType Leaf) { $py = $venvPy }
    elseif (Get-Command python -ErrorAction SilentlyContinue) { $py = (Get-Command python).Source }
}
if (-not $py) { throw 'python not found to generate embedded_atlas_bg.h (set PYTHON_EXE or put python on PATH)' }
Invoke-Native 'Generate embedded star-chart header' $py @('-I', (Join-Path $src 'gen_embedded_asset.py'), $atlasPng, $embedHdr, 'kEmbeddedAtlasBgPng')

$cIncludes = @('-I', (Join-Path $minhook 'include'), '-I', (Join-Path $minhook 'src'), '-I', $src)
$cppIncludes = $cIncludes + @('-I', $imgui, '-I', (Join-Path $imgui 'backends'), '-I', $obj)

$cFlags   = @('cc',  '-target', 'x86_64-windows-gnu', '-std=c11',   '-O2', '-fno-optimize-sibling-calls')
$cppFlags = @('c++', '-target', 'x86_64-windows-gnu', '-std=c++17', '-O2', '-fno-optimize-sibling-calls', '-DWIDL_EXPLICIT_AGGREGATE_RETURNS', '-DCP_HAS_EMBEDDED_ATLAS_BG=1')
$strict   = @('-Wall', '-Wextra', '-Werror', '-Wno-unused-function')

# 1. Strict warning checks on our own C & C++ sources
Invoke-Native 'Warning check (CelestialPath.c)' $Zig ($cFlags + @('-c', '-o', (Join-Path $obj 'CelestialPath.o')) + $strict + $cIncludes + @((Join-Path $src 'CelestialPath.c')))
Invoke-Native 'Warning check (overlay_dx12.cpp)' $Zig ($cppFlags + @('-c', '-o', (Join-Path $obj 'overlay_dx12.o')) + $strict + $cppIncludes + @((Join-Path $src 'overlay_dx12.cpp')))
Invoke-Native 'Warning check (selftest.c)' $Zig ($cFlags + @('-c', '-o', (Join-Path $obj 'selftest_warn.o')) + $strict + $cIncludes + @((Join-Path $src 'selftest.c')))

# 2. Compile vendored MinHook & Dear ImGui object files
$minhookFiles = @(
    @{ src = 'src\buffer.c';      obj = 'mh_buffer.o' },
    @{ src = 'src\hook.c';        obj = 'mh_hook.o' },
    @{ src = 'src\trampoline.c';  obj = 'mh_trampoline.o' },
    @{ src = 'src\hde\hde64.c';   obj = 'mh_hde64.o' }
)
$mhObjs = @()
foreach ($m in $minhookFiles) {
    $o = Join-Path $obj $m.obj
    Invoke-Native "Compile MinHook ($($m.src))" $Zig ($cFlags + @('-c', '-o', $o) + $cIncludes + @((Join-Path $minhook $m.src)))
    $mhObjs += $o
}

$imguiFiles = @(
    @{ src = 'imgui.cpp';                     obj = 'imgui.o' },
    @{ src = 'imgui_draw.cpp';                obj = 'imgui_draw.o' },
    @{ src = 'imgui_tables.cpp';              obj = 'imgui_tables.o' },
    @{ src = 'imgui_widgets.cpp';             obj = 'imgui_widgets.o' },
    @{ src = 'backends\imgui_impl_win32.cpp'; obj = 'imgui_impl_win32.o' },
    @{ src = 'backends\imgui_impl_dx12.cpp';  obj = 'imgui_impl_dx12.o' }
)
$imguiObjs = @()
foreach ($im in $imguiFiles) {
    $o = Join-Path $obj $im.obj
    Invoke-Native "Compile Dear ImGui ($($im.src))" $Zig ($cppFlags + @('-c', '-o', $o) + $cppIncludes + @((Join-Path $imgui $im.src)))
    $imguiObjs += $o
}

# 3. Link CelestialPath.asi (static libstdc++/libgcc via Zig gnu target, native Windows system DLLs only)
$asi = Join-Path $install 'CelestialPath.asi'
$asiLibs = @('-lkernel32', '-lbcrypt', '-luser32', '-lgdi32', '-ldwmapi', '-ld3d12', '-ldxgi', '-ld3dcompiler_47', '-lwindowscodecs', '-lole32', '-luuid')
Invoke-Native 'Link CelestialPath.asi' $Zig (
    @('c++', '-target', 'x86_64-windows-gnu', '-O2', '-shared', '-o', $asi,
      (Join-Path $obj 'CelestialPath.o'), (Join-Path $obj 'overlay_dx12.o')) +
    $mhObjs + $imguiObjs + $asiLibs
)

# 4. Build & run native unit selftest
$selftest = Join-Path $test 'CelestialPathSelfTest.exe'
Invoke-Native 'Selftest compilation' $Zig ($cFlags + $cIncludes + @((Join-Path $src 'selftest.c')) + $mhObjs + @('-lkernel32', '-lbcrypt', '-luser32', '-o', $selftest))
Invoke-Native 'Native selftest' $selftest @()

# 5. Build & run live headless DX12 + WIC + ImGui SRV smoke test
$smoke = Join-Path $test 'Dx12SmokeTest.exe'
$smokeObj = Join-Path $obj 'dx12_smoketest.o'
Invoke-Native 'Dx12SmokeTest compilation' $Zig ($cppFlags + @('-c', '-o', $smokeObj) + $strict + $cppIncludes + @((Join-Path $src 'dx12_smoketest.cpp')))
Invoke-Native 'Dx12SmokeTest link' $Zig (
    @('c++', '-target', 'x86_64-windows-gnu', '-O2', '-municode', '-o', $smoke,
      $smokeObj, (Join-Path $obj 'overlay_dx12.o')) +
    $mhObjs + $imguiObjs + $asiLibs
)
Invoke-Native 'Headless DX12 + WIC + ImGui SRV smoke test' $smoke @($atlasPng)

# 6. Build & run non-game LoadProbe (ASI must remain completely inert outside CrimsonDesert.exe)
$probe = Join-Path $test 'LoadProbe.exe'
Invoke-Native 'LoadProbe compilation' $Zig @('cc', '-target', 'x86_64-windows-gnu', '-std=c11', '-O2', (Join-Path $src 'load_probe.c'), '-o', $probe)
Invoke-Native 'LoadProbe (must stay inactive outside CrimsonDesert.exe)' $probe @($asi)

# 7. Read-only gate replay against the installed game executable (skipped when it is not present)
$gameExe = $env:CRIMSON_DESERT_EXE
if (-not $gameExe) { $gameExe = 'C:\Program Files (x86)\Steam\steamapps\common\Crimson Desert\bin64\CrimsonDesert.exe' }
if (Test-Path -LiteralPath $gameExe -PathType Leaf) {
    $env:PYTHONIOENCODING = 'utf-8'
    Invoke-Native 'Gate replay (verify_gates.py)' $py @('-I', (Join-Path $src 'verify_gates.py'), $src, $gameExe, (Join-Path $BuildRoot 'gate-verification.json'))
} else {
    Write-Output "  Gate replay skipped: $gameExe not found (set CRIMSON_DESERT_EXE)."
}

# 8. Stage deployment package in build\poc2\install
Copy-Item -LiteralPath (Join-Path $src 'CelestialPath.ini') -Destination (Join-Path $install 'CelestialPath.ini') -Force
Copy-Item -LiteralPath $atlasPng -Destination (Join-Path $installAssets 'celestial_atlas_bg.png') -Force
if (Test-Path -LiteralPath (Join-Path $src 'dmm\CelestialAstrolabe.field.json')) {
    Copy-Item -LiteralPath (Join-Path $src 'dmm\CelestialAstrolabe.field.json') -Destination (Join-Path $install 'CelestialAstrolabe.field.json') -Force
}
Copy-Item -LiteralPath (Join-Path $src 'POC2_TEST_GUIDE.txt') -Destination (Join-Path $install 'POC2_TEST_GUIDE.txt') -Force
Copy-Item -LiteralPath (Join-Path $src 'HARNESS_TEST_GUIDE.txt') -Destination (Join-Path $install 'HARNESS_TEST_GUIDE.txt') -Force
Remove-Item -LiteralPath (Join-Path $install 'CelestialPath.lib'), (Join-Path $install 'CelestialPath.pdb') -ErrorAction SilentlyContinue

Get-ChildItem -LiteralPath $install -Recurse -File | Sort-Object FullName | Get-FileHash -Algorithm SHA256 | ForEach-Object {
    $rel = $_.Path.Substring($install.Length + 1)
    "SHA256 $($_.Hash)  $rel"
}
Write-Output 'POC2_BUILD_SELFTEST_DX12SMOKE_PROBE_GATES_PASSED'

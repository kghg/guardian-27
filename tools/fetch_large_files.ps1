# Restore large files (>=50 MB) from the GitHub release assets and verify SHA-256.
# Requires: gh (GitHub CLI), logged in with access to this private repo.
# Usage: powershell -ExecutionPolicy Bypass -File tools\fetch_large_files.ps1 [-Force]
param([switch]$Force)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Repo = 'kghg/guardian-27'
$Tag = 'v27-rev-n'
$Items = @(
  @{ Path = 'models/audio-candidate/ggml-base-q5_1.bin'; Asset = 'ggml-base-q5_1.bin'; Sha = '422f1ae452ade6f30a004d7e5c6a43195e4433bc370bf23fac9cc591f01a8898' }
  @{ Path = 'models/audio-candidate/ggml-base.bin'; Asset = 'ggml-base.bin'; Sha = '60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe' }
  @{ Path = 'models/audio-candidate/ggml-tiny.bin'; Asset = 'ggml-tiny.bin'; Sha = 'be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21' }
  @{ Path = 'models/visual-dual/640m.onnx'; Asset = '640m.onnx'; Sha = '04fe3d77980780c1f8297dc6d7f942fd5b3abe6942a188f742a85241e4f634eb' }
  @{ Path = 'wheelhouse/opencv_python_headless-5.1.0.95-cp37-abi3-manylinux_2_28_x86_64.whl'; Asset = 'opencv_python_headless-5.1.0.95-cp37-abi3-manylinux_2_28_x86_64.whl'; Sha = '7d387d4a64abe0c737440d38b5a90822f9bbcc10c8ce06a35904d6ecf7a2fb30' }
)
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'gh (GitHub CLI) not found: https://cli.github.com/' }
$Tmp = Join-Path ([System.IO.Path]::GetTempPath()) ([System.Guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $Tmp | Out-Null
$Fail = 0
try {
  foreach ($i in $Items) {
    $Dest = Join-Path $Root ($i.Path -replace '/', [System.IO.Path]::DirectorySeparatorChar)
    if ((Test-Path $Dest) -and (-not $Force) -and ((Get-FileHash -Algorithm SHA256 $Dest).Hash.ToLower() -eq $i.Sha)) { Write-Host "OK (already present) $($i.Path)"; continue }
    gh release download $Tag --repo $Repo --pattern $i.Asset --dir $Tmp --clobber
    if ($LASTEXITCODE -ne 0) { throw "download failed: $($i.Asset)" }
    $Src = Join-Path $Tmp $i.Asset
    $Got = (Get-FileHash -Algorithm SHA256 $Src).Hash.ToLower()
    if ($Got -ne $i.Sha) { Write-Error "SHA256 MISMATCH $($i.Path): got $Got want $($i.Sha)"; $Fail = 1; continue }
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Dest) | Out-Null
    Move-Item -Force $Src $Dest
    Write-Host "OK (restored) $($i.Path)"
  }
} finally { Remove-Item -Recurse -Force $Tmp }
if ($Fail -ne 0) { exit 2 }
Write-Host 'All large files present and verified.'

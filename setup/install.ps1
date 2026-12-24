<#
Local Art Studio: one-step install (started by install.bat).

Everything goes inside the studio folder, so the studio is self-contained:
  ComfyUI_windows_portable\   ComfyUI, the drawing engine, with its own Python (about 8 GB)
  ...\ComfyUI\models\         the AI models (about 8 GB for the starter set, about 28 GB for all four)
  models\clip\                the small CLIP files for the optional "right animal?" check
No Python, Git or other program has to be installed first. To remove the studio, delete its folder.

Options (all optional):
  -Models starter|all|none    which models to download; without it the script asks
  -ComfyDir <folder>          use a ComfyUI portable build you already have, instead of downloading one
  -Yes                        do not ask questions (take the defaults)
#>
param(
    [ValidateSet('', 'starter', 'all', 'none')][string]$Models = '',
    [string]$ComfyDir = '',
    [switch]$Yes
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$Studio = Split-Path -Parent $PSScriptRoot
$Downloads = Join-Path $Studio 'downloads'
$LocalComfy = Join-Path $Studio 'ComfyUI_windows_portable'
$ComfyUrl = 'https://github.com/Comfy-Org/ComfyUI/releases/latest/download/ComfyUI_windows_portable_nvidia.7z'
$SevenZipUrl = 'https://www.7-zip.org/a/7zr.exe'   # the small official 7-Zip unpacker (LGPL), only used if Windows cannot unpack .7z
$SysTar = Join-Path $env:SystemRoot 'System32\tar.exe'

function Say($text) { Write-Host ''; Write-Host "  $text" -ForegroundColor Cyan }
function Note($text) { Write-Host "    $text" }
function Stop-Install($text) { Write-Host ''; Write-Host "  STOPPED: $text" -ForegroundColor Red; exit 1 }
function Test-Comfy($dir) { $dir -and (Test-Path (Join-Path $dir 'python_embeded\python.exe')) -and (Test-Path (Join-Path $dir 'ComfyUI\main.py')) }
function Get-File($url, $out) {
    # curl.exe is part of Windows 10 and 11. -C - carries on a broken download.
    & curl.exe -L --fail --retry 5 -C - -o "$out.part" $url
    if ($LASTEXITCODE -ne 0) { Stop-Install "could not download $url (is the internet connection working?)" }
    Move-Item -Force "$out.part" $out
}

Write-Host ''
Write-Host '  ============================================================'
Write-Host '   Local Art Studio: install'
Write-Host '  ============================================================'
Note "Studio folder: $Studio"

# ---- 1. Checks ------------------------------------------------------------------------------------------------
Say '1/5  Checking this computer'
if (-not (Get-Command curl.exe -ErrorAction SilentlyContinue)) { Stop-Install 'curl.exe was not found. It is part of Windows 10 (version 1803 and newer) and Windows 11.' }
$gpu = ''
try { $gpu = (& nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>$null | Select-Object -First 1) } catch { }
if ($gpu) { Note "Graphics card: $gpu" }
else {
    Write-Host '    No NVIDIA graphics card was found (nvidia-smi did not answer).' -ForegroundColor Yellow
    Write-Host '    The studio needs an NVIDIA card with 6 GB of memory or more. The install can continue,' -ForegroundColor Yellow
    Write-Host '    but drawing will probably not work on this computer.' -ForegroundColor Yellow
}
if ($Studio.Length -gt 90) {
    Write-Host "    This folder has a long path ($($Studio.Length) letters). Windows can fail on very long paths;" -ForegroundColor Yellow
    Write-Host '    if the install fails, move the studio to a short folder such as D:\local-art-studio.' -ForegroundColor Yellow
}

# ---- which ComfyUI: one given, one already used by the studio, or a new one inside the studio folder ------------
$Comfy = ''
if ($ComfyDir) {
    if (-not (Test-Comfy $ComfyDir)) { Stop-Install "$ComfyDir is not a ComfyUI portable build (it must hold 'python_embeded' and 'ComfyUI')." }
    $Comfy = (Resolve-Path $ComfyDir).Path
} elseif (Test-Comfy $LocalComfy) { $Comfy = $LocalComfy }
elseif (Test-Comfy $env:COMFYUI_DIR) { $Comfy = $env:COMFYUI_DIR }
$needComfy = -not $Comfy
if ($Comfy) { Note "ComfyUI: already here ($Comfy)" } else { Note 'ComfyUI: will be downloaded into the studio folder (about 2 GB to download, about 8 GB unpacked)' }

# ---- which models ----------------------------------------------------------------------------------------------
if (-not $Models) {
    if ($Yes) { $Models = 'starter' }
    else {
        Write-Host ''
        Write-Host '    Which models do you want?'
        Write-Host '      1  Starter: Z-Image Turbo and the background remover (about 8 GB). Enough to start. [default]'
        Write-Host '      2  All four models (about 28 GB). You can also add them later by running install.bat again.'
        Write-Host '      3  None now.'
        $a = Read-Host '    Type 1, 2 or 3 and press Enter'
        $Models = switch ($a.Trim()) { '2' { 'all' } '3' { 'none' } default { 'starter' } }
    }
}
$needGb = $(if ($needComfy) { 11 } else { 0 }) + $(switch ($Models) { 'all' { 29 } 'starter' { 9 } default { 0 } })
$drive = Get-PSDrive -Name $Studio.Substring(0, 1)
$freeGb = [math]::Round($drive.Free / 1GB)
Note "Disk space: about $needGb GB needed, $freeGb GB free on drive $($drive.Name):"
if ($freeGb -lt $needGb) { Stop-Install "not enough free disk space on drive $($drive.Name):. Free some space, or move the studio folder to a bigger drive, and run install.bat again." }

# ---- 2. ComfyUI ------------------------------------------------------------------------------------------------
Say '2/5  ComfyUI (the drawing engine)'
if ($needComfy) {
    New-Item -ItemType Directory -Force $Downloads | Out-Null
    $archive = Join-Path $Downloads 'ComfyUI_windows_portable_nvidia.7z'
    if (-not (Test-Path $archive)) { Note 'Downloading (about 2 GB)...'; Get-File $ComfyUrl $archive } else { Note 'Download already here.' }
    Note 'Unpacking (a few minutes)...'
    $unpack = Join-Path $Downloads 'unpack'
    if (Test-Path $unpack) { Remove-Item -Recurse -Force $unpack }
    New-Item -ItemType Directory -Force $unpack | Out-Null
    $ok = $false
    if (Test-Path $SysTar) {
        # Windows' own tar can unpack .7z on recent versions. Its messages are hidden; the result is checked below.
        $p = Start-Process -FilePath $SysTar -ArgumentList @('-xf', "`"$archive`"", '-C', "`"$unpack`"") -NoNewWindow -Wait -PassThru -RedirectStandardError (Join-Path $Downloads 'tar-errors.txt')
        $ok = ($p.ExitCode -eq 0) -and (Get-ChildItem $unpack -Recurse -Filter 'main.py' -Depth 2 -ErrorAction SilentlyContinue)
    }
    if (-not $ok) {
        Note 'Windows could not unpack it by itself; fetching the small 7-Zip unpacker (7zr.exe from 7-zip.org)...'
        if (Test-Path $unpack) { Remove-Item -Recurse -Force $unpack }
        New-Item -ItemType Directory -Force $unpack | Out-Null
        $sz = Join-Path $Downloads '7zr.exe'
        if (-not (Test-Path $sz)) { Get-File $SevenZipUrl $sz }
        & $sz x $archive "-o$unpack" -y | Out-Null
        if ($LASTEXITCODE -ne 0) { Stop-Install 'could not unpack ComfyUI. Delete the "downloads" folder and run install.bat again.' }
    }
    $found = Get-ChildItem $unpack -Directory | Where-Object { Test-Comfy $_.FullName } | Select-Object -First 1
    if (-not $found) { if (Test-Comfy $unpack) { $found = Get-Item $unpack } else { Stop-Install 'the unpacked download does not look like ComfyUI portable.' } }
    Move-Item -Force $found.FullName $LocalComfy
    Remove-Item -Recurse -Force $unpack -ErrorAction SilentlyContinue
    Remove-Item -Force $archive, (Join-Path $Downloads 'tar-errors.txt') -ErrorAction SilentlyContinue   # frees about 2 GB
    $Comfy = $LocalComfy
    Note "ComfyUI is in $Comfy"
} else { Note 'Nothing to do.' }
$Py = Join-Path $Comfy 'python_embeded\python.exe'

# ---- 3. The GGUF loader (lets big models run on a small graphics card) ------------------------------------------
Say '3/5  The GGUF loader (city96/ComfyUI-GGUF)'
$gguf = Join-Path $Comfy 'ComfyUI\custom_nodes\ComfyUI-GGUF'
if (-not (Test-Path (Join-Path $gguf 'nodes.py'))) {
    New-Item -ItemType Directory -Force $Downloads | Out-Null
    $zip = Join-Path $Downloads 'ComfyUI-GGUF.zip'
    Get-File 'https://github.com/city96/ComfyUI-GGUF/archive/refs/heads/main.zip' $zip
    $tmp = Join-Path $Downloads 'gguf'
    if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
    Expand-Archive -Path $zip -DestinationPath $tmp -Force
    if (Test-Path $gguf) { Remove-Item -Recurse -Force $gguf }
    Move-Item (Get-ChildItem $tmp -Directory | Select-Object -First 1).FullName $gguf
    Remove-Item -Recurse -Force $tmp, $zip -ErrorAction SilentlyContinue
    Note 'Installed.'
} else { Note 'Already here.' }

# ---- 4. Python libraries (into ComfyUI's own Python, so nothing touches the rest of the computer) ---------------
Say '4/5  Python libraries'
if (Test-Path (Join-Path $Studio '.venv\Scripts\python.exe')) { Note 'This studio has its own .venv; leaving it as it is.' }
& $Py -s -m pip install --quiet --disable-pip-version-check --no-warn-script-location -r (Join-Path $gguf 'requirements.txt') -r (Join-Path $Studio 'requirements.txt')
if ($LASTEXITCODE -ne 0) { Stop-Install 'pip could not install the Python libraries (is the internet connection working?).' }
Note 'Done.'

# ---- remember a ComfyUI that is not inside the studio folder ----------------------------------------------------
if ($Comfy -ne $LocalComfy) {
    Set-Content -Path (Join-Path $Studio 'comfyui-folder.txt') -Value $Comfy -Encoding ASCII
    Note "The studio will use the ComfyUI in $Comfy (written to comfyui-folder.txt)."
}

# ---- 5. Models -------------------------------------------------------------------------------------------------
Say "5/5  Models ($Models)"
if ($Models -ne 'none') {
    & cmd.exe /c "`"$Studio\setup\download-models.bat`" `"$Comfy`" $Models nopause"
    if ($LASTEXITCODE -ne 0) { Stop-Install 'some model files could not be downloaded. Run install.bat again: it carries on where it stopped.' }
} else { Note 'Skipped. Run install.bat again when you want them.' }
Remove-Item -Force (Join-Path $Downloads '7zr.exe') -ErrorAction SilentlyContinue
if ((Test-Path $Downloads) -and -not (Get-ChildItem $Downloads -Force)) { Remove-Item -Force $Downloads }

Write-Host ''
Write-Host '  ============================================================' -ForegroundColor Green
Write-Host '   Ready. Double-click open-studio.bat to open the web page.' -ForegroundColor Green
Write-Host '   Choose the Demo project, write a prompt, Add to queue, Start drawing.' -ForegroundColor Green
Write-Host '  ============================================================' -ForegroundColor Green
exit 0

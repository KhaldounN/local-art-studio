@echo off
rem Local Art Studio: downloads the AI models into ComfyUI (about 28 GB), plus the GGUF loader.
rem
rem   setup\download-models.bat                      uses the ComfyUI folder from studio\config.py
rem   setup\download-models.bat "D:\ComfyUI_windows_portable"     or give the folder here
rem   setup\download-models.bat "" starter              only Z-Image Turbo and the background remover (about 8 GB)
rem install.bat runs this script for you; you only need it by itself to add models later.
rem
rem The ComfyUI folder is the one that holds "python_embeded" and "ComfyUI" (the Windows portable build).
rem Set the environment variable COMFYUI_DIR once and both this script and the studio use it.
rem Safe to run again: curl -C - resumes a broken download, finished files are skipped.
rem
rem Licences of what is downloaded (read the current text on each model's page before you sell anything):
rem   Z-Image Turbo, FLUX.2 klein 4B, FLUX.1 schnell, Qwen3 4B, T5 v1.1 XXL, ComfyUI-GGUF: Apache 2.0
rem   clip_l, BiRefNet, CLIP (ONNX): MIT
rem   DreamShaper XL Lightning: CreativeML Open RAIL++-M (it lists uses that are not allowed)
setlocal
title Local Art Studio: downloading models
set "STUDIO=%~dp0.."
set "DONE=%~dp0download-models.done"
set "FAILED=%~dp0download-models.failed"
set "HF=https://huggingface.co"
del "%DONE%" 2>nul
del "%FAILED%" 2>nul

rem --- where is ComfyUI? 1) the folder given to this script, 2) studio\config.py (COMFYUI_DIR or its default)
set "C=%~1"
set "ALL=1"
if /i "%~2"=="starter" set "ALL="
set "NOPAUSE=%~3"
if not defined C if exist "%STUDIO%\.venv\Scripts\python.exe" for /f "usebackq delims=" %%i in (`""%STUDIO%\.venv\Scripts\python.exe" "%STUDIO%\studio.py" comfy"`) do set "C=%%i"
if not defined C if exist "%STUDIO%\ComfyUI_windows_portable\python_embeded\python.exe" set "C=%STUDIO%\ComfyUI_windows_portable"
if not defined C for /f "usebackq delims=" %%i in (`python "%STUDIO%\studio.py" comfy 2^>nul`) do set "C=%%i"
if not defined C set "C=%COMFYUI_DIR%"
if not defined C goto :nocomfy
if not exist "%C%\ComfyUI\models" goto :nocomfy
if not exist "%C%\python_embeded\python.exe" goto :nocomfy
set "M=%C%\ComfyUI\models"
echo  ComfyUI folder: %C%
echo.

echo  1/3  The GGUF loader (city96/ComfyUI-GGUF)...
rem (downloaded as a zip and unpacked with the tar that is part of Windows, so Git is not needed)
if not exist "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF\nodes.py" call :gguf
if not exist "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF\nodes.py" ( echo   FAILED: could not fetch ComfyUI-GGUF. & echo ComfyUI-GGUF>> "%FAILED%" )
if exist "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF\requirements.txt" "%C%\python_embeded\python.exe" -s -m pip install --quiet -r "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF\requirements.txt"

echo  2/3  Model files for ComfyUI...
if defined ALL call :get "%M%\checkpoints"        DreamShaperXL_Lightning.safetensors %HF%/Lykon/dreamshaper-xl-lightning/resolve/main/DreamShaperXL_Lightning.safetensors
call :get "%M%\diffusion_models"   z_image_turbo-Q4_K_S.gguf           %HF%/jayn7/Z-Image-Turbo-GGUF/resolve/main/z_image_turbo-Q4_K_S.gguf
call :get "%M%\text_encoders"      Qwen3-4B-Q4_K_M.gguf                %HF%/unsloth/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf
call :get "%M%\vae"                ae.safetensors                      %HF%/Comfy-Org/Z-Image-Turbo/resolve/main/split_files/vae/ae.safetensors
if defined ALL call :get "%M%\diffusion_models"   flux-2-klein-4b-Q5_K_M.gguf         %HF%/unsloth/FLUX.2-klein-4B-GGUF/resolve/main/flux-2-klein-4b-Q5_K_M.gguf
if defined ALL call :get "%M%\vae"                flux2-vae.safetensors               %HF%/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files/vae/flux2-vae.safetensors
if defined ALL call :get "%M%\diffusion_models"   flux1-schnell-Q4_K_S.gguf           %HF%/city96/FLUX.1-schnell-gguf/resolve/main/flux1-schnell-Q4_K_S.gguf
if defined ALL call :get "%M%\text_encoders"      t5-v1_1-xxl-encoder-Q4_K_M.gguf     %HF%/city96/t5-v1_1-xxl-encoder-gguf/resolve/main/t5-v1_1-xxl-encoder-Q4_K_M.gguf
if defined ALL call :get "%M%\text_encoders"      clip_l.safetensors                  %HF%/comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors
call :get "%M%\background_removal" birefnet.safetensors                %HF%/Comfy-Org/BiRefNet/resolve/main/background_removal/birefnet.safetensors

echo  3/3  CLIP for the optional "right animal?" check (into the studio's own models\clip folder)...
if defined ALL call :get "%STUDIO%\models\clip" vision_model_quantized.onnx %HF%/Xenova/clip-vit-base-patch32/resolve/main/onnx/vision_model_quantized.onnx
if defined ALL call :get "%STUDIO%\models\clip" text_model_quantized.onnx   %HF%/Xenova/clip-vit-base-patch32/resolve/main/onnx/text_model_quantized.onnx
if defined ALL call :get "%STUDIO%\models\clip" tokenizer.json              %HF%/Xenova/clip-vit-base-patch32/resolve/main/tokenizer.json

if exist "%FAILED%" ( echo. & echo  SOME FILES FAILED, see above. Run this again to resume. & if not defined NOPAUSE pause
  exit /b 1 )
echo ok> "%DONE%"
echo.
echo  ============================================================
echo   DONE. The models are in place. Open the studio with open-studio.bat
echo  ============================================================
if not defined NOPAUSE timeout /t 20
exit /b 0

:nocomfy
echo.
echo  ComfyUI was not found.
if defined C echo  Looked in: %C%
echo  This script needs the folder of the Windows portable build of ComfyUI,
echo  the one that holds "python_embeded" and "ComfyUI".
echo  The easy way: double-click install.bat, it downloads ComfyUI into the studio folder.
echo  Or give your own:    setup\download-models.bat "D:\ComfyUI_windows_portable"
echo  or set it once:      setx COMFYUI_DIR "D:\ComfyUI_windows_portable"   (then open a new window)
echo.
pause
exit /b 1

:gguf
set "GZ=%TEMP%\ComfyUI-GGUF-main.zip"
curl.exe -L --fail --retry 5 -o "%GZ%" https://github.com/city96/ComfyUI-GGUF/archive/refs/heads/main.zip
if errorlevel 1 exit /b 1
"%SystemRoot%\System32\tar.exe" -xf "%GZ%" -C "%C%\ComfyUI\custom_nodes"
del "%GZ%" 2>nul
if exist "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF-main" ren "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF-main" ComfyUI-GGUF
exit /b 0

:get
rem %1 = folder, %2 = file name, %3 = where to download it from
if not exist "%~1" mkdir "%~1"
if exist "%~1\%2" if not exist "%~1\%2.part" ( echo   have %2 & exit /b 0 )
echo   downloading %2 ...
curl.exe -L --fail --retry 5 -C - -o "%~1\%2.part" "%3"
if errorlevel 1 ( echo   FAILED %2 & echo %2>> "%FAILED%" & exit /b 1 )
move /y "%~1\%2.part" "%~1\%2" >nul
exit /b 0

@echo off
rem Local Art Studio: downloads the AI models into ComfyUI (about 28 GB), plus the GGUF loader.
rem
rem   setup\download-models.bat                      uses the ComfyUI folder from studio\config.py
rem   setup\download-models.bat "D:\ComfyUI_windows_portable"     or give the folder here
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
if not defined C if exist "%STUDIO%\.venv\Scripts\python.exe" for /f "usebackq delims=" %%i in (`""%STUDIO%\.venv\Scripts\python.exe" "%STUDIO%\studio.py" comfy"`) do set "C=%%i"
if not defined C for /f "usebackq delims=" %%i in (`python "%STUDIO%\studio.py" comfy 2^>nul`) do set "C=%%i"
if not defined C set "C=%COMFYUI_DIR%"
if not defined C goto :nocomfy
if not exist "%C%\ComfyUI\models" goto :nocomfy
if not exist "%C%\python_embeded\python.exe" goto :nocomfy
set "M=%C%\ComfyUI\models"
echo  ComfyUI folder: %C%
echo.

echo  1/3  The GGUF loader (city96/ComfyUI-GGUF)...
if not exist "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF" git clone --depth 1 https://github.com/city96/ComfyUI-GGUF "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF"
if not exist "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF" ( echo   FAILED: could not fetch ComfyUI-GGUF. Is Git installed? & echo ComfyUI-GGUF>> "%FAILED%" )
if exist "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF\requirements.txt" "%C%\python_embeded\python.exe" -s -m pip install --quiet -r "%C%\ComfyUI\custom_nodes\ComfyUI-GGUF\requirements.txt"

echo  2/3  Model files for ComfyUI...
call :get "%M%\checkpoints"        DreamShaperXL_Lightning.safetensors %HF%/Lykon/dreamshaper-xl-lightning/resolve/main/DreamShaperXL_Lightning.safetensors
call :get "%M%\diffusion_models"   z_image_turbo-Q4_K_S.gguf           %HF%/jayn7/Z-Image-Turbo-GGUF/resolve/main/z_image_turbo-Q4_K_S.gguf
call :get "%M%\text_encoders"      Qwen3-4B-Q4_K_M.gguf                %HF%/unsloth/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf
call :get "%M%\vae"                ae.safetensors                      %HF%/Comfy-Org/Z-Image-Turbo/resolve/main/split_files/vae/ae.safetensors
call :get "%M%\diffusion_models"   flux-2-klein-4b-Q5_K_M.gguf         %HF%/unsloth/FLUX.2-klein-4B-GGUF/resolve/main/flux-2-klein-4b-Q5_K_M.gguf
call :get "%M%\vae"                flux2-vae.safetensors               %HF%/Comfy-Org/Flux-2-Klein-4B/resolve/main/split_files/vae/flux2-vae.safetensors
call :get "%M%\diffusion_models"   flux1-schnell-Q4_K_S.gguf           %HF%/city96/FLUX.1-schnell-gguf/resolve/main/flux1-schnell-Q4_K_S.gguf
call :get "%M%\text_encoders"      t5-v1_1-xxl-encoder-Q4_K_M.gguf     %HF%/city96/t5-v1_1-xxl-encoder-gguf/resolve/main/t5-v1_1-xxl-encoder-Q4_K_M.gguf
call :get "%M%\text_encoders"      clip_l.safetensors                  %HF%/comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors
call :get "%M%\background_removal" birefnet.safetensors                %HF%/Comfy-Org/BiRefNet/resolve/main/background_removal/birefnet.safetensors

echo  3/3  CLIP for the optional "right animal?" check (into the studio's own models\clip folder)...
call :get "%STUDIO%\models\clip" vision_model_quantized.onnx %HF%/Xenova/clip-vit-base-patch32/resolve/main/onnx/vision_model_quantized.onnx
call :get "%STUDIO%\models\clip" text_model_quantized.onnx   %HF%/Xenova/clip-vit-base-patch32/resolve/main/onnx/text_model_quantized.onnx
call :get "%STUDIO%\models\clip" tokenizer.json              %HF%/Xenova/clip-vit-base-patch32/resolve/main/tokenizer.json

if exist "%FAILED%" ( echo. & echo  SOME FILES FAILED, see above. Run this again to resume. & pause & exit /b 1 )
echo ok> "%DONE%"
echo.
echo  ============================================================
echo   DONE. All models are in place. Open the studio with open-studio.bat
echo  ============================================================
timeout /t 20
exit /b 0

:nocomfy
echo.
echo  ComfyUI was not found.
if defined C echo  Looked in: %C%
echo  This script needs the folder of the Windows portable build of ComfyUI,
echo  the one that holds "python_embeded" and "ComfyUI".
echo  Give it like this:   setup\download-models.bat "D:\ComfyUI_windows_portable"
echo  or set it once:      setx COMFYUI_DIR "D:\ComfyUI_windows_portable"   (then open a new window)
echo.
pause
exit /b 1

:get
rem %1 = folder, %2 = file name, %3 = where to download it from
if not exist "%~1" mkdir "%~1"
if exist "%~1\%2" if not exist "%~1\%2.part" ( echo   have %2 & exit /b 0 )
echo   downloading %2 ...
curl.exe -L --fail --retry 5 -C - -o "%~1\%2.part" "%3"
if errorlevel 1 ( echo   FAILED %2 & echo %2>> "%FAILED%" & exit /b 1 )
move /y "%~1\%2.part" "%~1\%2" >nul
exit /b 0

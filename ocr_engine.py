import json
import os
import subprocess
import tempfile
from pathlib import Path
from PySide6.QtGui import QImage


PS_OCR_SCRIPT = r"""
param([string]$ImagePath)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]

function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    return $netTask.GetAwaiter().GetResult()
}

[Windows.Storage.Streams.InMemoryRandomAccessStream, Windows.Storage.Streams, ContentType=WindowsRuntime] | Out-Null
[Windows.Storage.Streams.DataWriter, Windows.Storage.Streams, ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.SoftwareBitmap, Windows.Graphics.Imaging, ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null

$bytes = [System.IO.File]::ReadAllBytes($ImagePath)
$memStream = New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
$writer = New-Object Windows.Storage.Streams.DataWriter($memStream.GetOutputStreamAt(0))
$writer.WriteBytes($bytes)
$storeTask = $writer.StoreAsync()
Await $storeTask ([uint32]) | Out-Null
$memStream.Seek(0)

$decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($memStream)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
if ($bitmap.BitmapPixelFormat -ne [Windows.Graphics.Imaging.BitmapPixelFormat]::Bgra8) {
    $bitmap = [Windows.Graphics.Imaging.SoftwareBitmap]::Convert($bitmap, [Windows.Graphics.Imaging.BitmapPixelFormat]::Bgra8)
}

$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if ($null -eq $engine) {
    $langs = [Windows.Media.Ocr.OcrEngine]::AvailableRecognizerLanguages
    if ($langs.Count -gt 0) {
        $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($langs[0])
    }
}

if ($null -eq $engine) {
    Write-Output '{"text":"","lines":[]}'
    exit 0
}

$ocrResult = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])

$lines = @()
foreach ($line in $ocrResult.Lines) {
    $words = @()
    foreach ($word in $line.Words) {
        $rect = $word.BoundingRect
        $words += @{
            text = $word.Text
            x = [math]::Round($rect.X, 1)
            y = [math]::Round($rect.Y, 1)
            w = [math]::Round($rect.Width, 1)
            h = [math]::Round($rect.Height, 1)
        }
    }
    $lines += @{
        text = $line.Text
        words = $words
    }
}

$output = @{
    text = $ocrResult.Text
    lines = $lines
}

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$output | ConvertTo-Json -Depth 6 -Compress
"""


def run_windows_ocr(qimage: QImage) -> dict:
    """Windows 11 내장 OCR 엔진으로 이미지에서 텍스트와 단어 좌표를 추출합니다."""
    tmp_dir = os.path.join(tempfile.gettempdir(), "capture_tool_ocr")
    os.makedirs(tmp_dir, exist_ok=True)
    tmp_img = None
    tmp_ps1 = None
    try:
        fd_img, tmp_img = tempfile.mkstemp(suffix=".png", dir=tmp_dir)
        os.close(fd_img)
        qimage.save(tmp_img, "PNG")

        fd_ps, tmp_ps1 = tempfile.mkstemp(suffix=".ps1", dir=tmp_dir)
        os.close(fd_ps)
        with open(tmp_ps1, "w", encoding="utf-8-sig") as f:
            f.write(PS_OCR_SCRIPT)

        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                tmp_ps1,
                "-ImagePath",
                tmp_img,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            creationflags=creationflags,
        )
        raw = proc.stdout.strip()
        if not raw:
            return {"text": "", "lines": [], "error": proc.stderr.strip()}
        data = json.loads(raw)
        if isinstance(data.get("lines"), dict):
            data["lines"] = [data["lines"]]
        for line in data.get("lines", []):
            if isinstance(line.get("words"), dict):
                line["words"] = [line["words"]]
        return data
    except Exception as exc:
        return {"text": "", "lines": [], "error": str(exc)}
    finally:
        for path in (tmp_img, tmp_ps1):
            if path and os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass

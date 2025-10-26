import mlx_whisper
import shutil
import subprocess
import numpy as np
from typing import Any
import tempfile
import os

# Try to use pydub when available; otherwise fall back to ffmpeg-based
# conversion. This avoids requiring the `audioop`/`pyaudioop` extension.
try:
    from pydub import AudioSegment  # type: ignore

    HAS_PYDUB = True
except Exception:
    AudioSegment = None  # type: ignore
    HAS_PYDUB = False


def preprocess_audio(sound: Any) -> Any:
    """pydub.AudioSegment を Whisper 用に前処理する (16kHz, 16bit, mono)。"""
    if not HAS_PYDUB:
        raise RuntimeError("preprocess_audio requires pydub but it is not available")
    if sound.frame_rate != 16000:
        sound = sound.set_frame_rate(16000)
    if sound.sample_width != 2:
        sound = sound.set_sample_width(2)
    if sound.channels != 1:
        sound = sound.set_channels(1)
    return sound


def _ffmpeg_convert_to_wav(src_path: str, dst_path: str) -> None:
    """Use ffmpeg to convert audio to 16kHz, 16-bit, mono WAV.

    Raises subprocess.CalledProcessError on failure. Requires `ffmpeg` on PATH.
    """
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        src_path,
        "-ar",
        "16000",
        "-ac",
        "1",
        "-sample_fmt",
        "s16",
        dst_path,
    ]
    # Run and allow output to be shown in case of errors.
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def transcribe_file(
    audio_file_path: str, model: str = "mlx-community/whisper-base-mlx"
) -> dict:
    """指定ファイルを前処理して Whisper (mlx_whisper) に渡し、結果を返す。

    戻り値は mlx_whisper.transcribe の返す辞書と同じ構造を返します。
    """
    tmp_wav = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_wav = tmp.name

        if HAS_PYDUB:
            # Import here so static analysis won't complain when pydub is missing
            from pydub import AudioSegment as _AudioSegment  # type: ignore

            audio = _AudioSegment.from_file(audio_file_path)
            audio = preprocess_audio(audio)
            audio.export(tmp_wav, format="wav")
        else:
            # Fallback: use ffmpeg to convert to desired wav format.
            # Ensure ffmpeg is available.
            if not shutil.which("ffmpeg"):
                raise RuntimeError(
                    "ffmpeg not found on PATH — required when pydub is unavailable"
                )
            _ffmpeg_convert_to_wav(audio_file_path, tmp_wav)

        result = mlx_whisper.transcribe(tmp_wav, path_or_hf_repo=model)
        return result
    finally:
        if tmp_wav and os.path.exists(tmp_wav):
            try:
                os.remove(tmp_wav)
            except Exception:
                pass


if __name__ == "__main__":
    # 直接実行で簡易テスト
    res = transcribe_file("files/input.wav")
    print(res)

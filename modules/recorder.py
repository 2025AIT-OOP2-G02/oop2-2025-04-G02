import ffmpeg
import sys
import os
from typing import Optional


def record_audio(
    duration: int = 10,
    output_file: str = "python-audio-output.wav",
    audio_idx: int = 1,
    overwrite: bool = False,
) -> Optional[str]:
    """Record audio on macOS using avfoundation via ffmpeg-python.

    Args:
        duration: seconds to record.
        output_file: path to save wav file.
        audio_idx: avfoundation audio device index (see ffmpeg -f avfoundation -list_devices true -i "").
        overwrite: whether to overwrite existing output_file.

    Returns:
        The path to the saved file on success, or None on failure.
    """
    try:
        if os.path.exists(output_file) and not overwrite:
            raise FileExistsError(
                f"出力ファイルが既に存在します: {output_file}. overwrite=False のため中止します。"
            )

        print(
            f"{duration}秒間、マイクからの録音を開始します... (avfoundation audio index: {audio_idx})"
        )
        input_device = f":{audio_idx}"

        (
            ffmpeg.input(input_device, format="avfoundation", t=duration)
            .output(output_file, acodec="pcm_s16le", ar="44100", ac=1)
            .run(overwrite_output=overwrite)
        )
        print(f"録音が完了しました。{output_file}に保存されました。")
        return output_file

    except ffmpeg.Error as e:
        try:
            msg = e.stderr.decode()
        except Exception:
            msg = str(e)
        print(f"エラーが発生しました: {msg}")
        return None
    except Exception as e:
        print(f"予期せぬエラー: {e}")
        return None


if __name__ == "__main__":
    # デフォルトパラメータ
    duration = 10
    output_file = "python-audio-output.wav"
    default_audio_index = 1

    # シンプルな CLI: 第一引数に audio index を指定可能、第二引数に overwrite フラグ 'overwrite'
    audio_idx = default_audio_index
    overwrite = False
    if len(sys.argv) >= 2:
        try:
            audio_idx = int(sys.argv[1])
        except ValueError:
            print(
                f"無効なデバイス番号が指定されました: {sys.argv[1]}。デフォルト {default_audio_index} を使用します。"
            )
    if len(sys.argv) >= 3 and sys.argv[2].lower() in (
        "y",
        "yes",
        "overwrite",
        "true",
        "1",
    ):
        overwrite = True

    record_audio(
        duration=duration,
        output_file=output_file,
        audio_idx=audio_idx,
        overwrite=overwrite,
    )


def record(
    duration: int = 10,
    output_path: str = "files/input.wav",
    device: Optional[str] = None,
    overwrite: bool = True,
) -> str:
    """Compatibility wrapper used by main.py.

    Args:
        duration: recording seconds
        output_path: path to write wav file
        device: either an avfoundation index like ':0' or an integer-like string or None
        overwrite: whether to overwrite an existing file

    Returns:
        path to recorded file (str). Raises RuntimeError on failure.
    """
    # Determine audio index from device
    audio_idx = 1
    if device is not None:
        # allow strings like ':0' or '0' or integer
        try:
            ds = str(device)
            if ds.startswith(":"):
                audio_idx = int(ds[1:])
            else:
                audio_idx = int(ds)
        except Exception:
            # fallback to default
            audio_idx = 1

    result = record_audio(
        duration=duration,
        output_file=output_path,
        audio_idx=audio_idx,
        overwrite=overwrite,
    )
    if not result:
        raise RuntimeError("録音に失敗しました")
    return result

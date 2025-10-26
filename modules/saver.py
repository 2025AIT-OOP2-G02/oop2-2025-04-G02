import os
import datetime
from pathlib import Path

# デフォルトの保存先ファイル
DEFAULT_OUTPUT_FILE = "files/output.txt"


def saver(text: str, output_file: str = DEFAULT_OUTPUT_FILE) -> str:
    """
    文字起こしされたテキストを新しいファイルとして保存する。

    - 指定の `output_file` が存在しない場合はそのファイル名で保存します。
    - 既に存在する場合は連番ファイル（例: output_1.txt, output_2.txt...）を作成して保存します。

    Args:
        text: 保存する文字列。
        output_file: ベースの出力ファイルパス（既定: files/output.txt）。

    Returns:
        作成したファイルのパス（文字列）。
    """
    out_path = Path(output_file)
    out_dir = out_path.parent
    if str(out_dir) and not out_dir.exists():
        out_dir.mkdir(parents=True, exist_ok=True)

    # 既にファイルがある場合は連番で新規ファイルを作る
    if out_path.exists():
        base = out_path.stem
        suffix = out_path.suffix or ".txt"
        n = 1
        while True:
            candidate = out_dir / f"{base}_{n}{suffix}"
            if not candidate.exists():
                file_path = candidate
                break
            n += 1
    else:
        file_path = out_path

    entry = f"[{datetime.datetime.now().isoformat()}]\n{text}\n"

    try:
        with file_path.open("w", encoding="utf-8") as f:
            f.write(entry)
        print(f"Transcript saved to {file_path}")
        return str(file_path)
    except IOError as e:
        print(f"Error: Failed to write to file {file_path}: {e}")
        raise

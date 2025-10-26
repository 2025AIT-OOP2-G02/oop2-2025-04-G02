#!/usr/bin/env python3
"""Simple pipeline runner: record -> transcribe -> save

Usage:
    python main.py --duration 10

This script calls into modules.recorder, modules.translator and modules.saver.
"""

import argparse
import sys

from modules import recorder, translator, saver


def main(duration: int = 10):
    try:
        print(f"Start pipeline: record {duration}s -> transcribe -> save")

        audio_path = recorder.record(
            duration=duration, output_path="files/input.wav", overwrite=True
        )

        result = translator.transcribe_file(audio_path)

        # extract text
        text = None
        if isinstance(result, dict):
            if "text" in result and result["text"]:
                text = result["text"]
            elif "segments" in result and isinstance(result["segments"], (list, tuple)):
                seg_texts = [
                    s.get("text", "") for s in result["segments"] if isinstance(s, dict)
                ]
                text = "\n".join([t for t in seg_texts if t])
            else:
                text = str(result)
        else:
            text = str(result)

        if not text:
            print("Warning: no text recognized from audio.")

        saved = saver.saver(
            text if text is not None else "", output_file="files/output.txt"
        )
        print(f"Pipeline finished. Transcript saved to: {saved}")

    except Exception as e:
        print(f"Error during pipeline: {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Record -> Transcribe -> Save pipeline"
    )
    parser.add_argument(
        "--duration", "-d", type=int, default=10, help="Recording duration in seconds"
    )
    args = parser.parse_args()
    main(duration=args.duration)

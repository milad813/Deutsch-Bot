"""Import private transcripts from Hueber's text-selectable 2022 Kursbuch PDF.

Run with a Python environment that has pdfplumber. The PDF and output
belong outside version control.
"""
import argparse
import json
from pathlib import Path
import re
import sys

import pdfplumber

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apps.curriculum.content.a1_audio import TRACKS


def import_transcripts(source):
    current_lesson = 0
    current_text = None
    sections = {}
    with pdfplumber.open(source) as document:
        for page in document.pages:
            for left, right in ((0, page.width / 2), (page.width / 2, page.width)):
                column = page.crop((left, 0, right, page.height))
                for line in column.extract_text_lines():
                    text = line["text"].strip()
                    lesson = re.fullmatch(r"Lektion (\d+)", text)
                    if lesson:
                        current_lesson = int(lesson[1])
                        current_text = None
                    elif re.match(r"^(?:Starten wir! )?Aufgabe \d+", text):
                        current_text = []
                        sections.setdefault((current_lesson, text), []).append(current_text)
                    elif current_text is not None and not re.match(
                        r"(?:Transkriptionen Kursbuch|Starten wir! A1 \||(?:978-3-19-)?716000-9 \| ©|\d{1,2}$)", text
                    ):
                        current_text.append(text)
    transcripts = {}
    for lesson, tracks in enumerate(TRACKS, start=1):
        for track, heading, occurrence, *_ in tracks:
            ref = f"starten-a1:KB:L{lesson:02d}:{track}"
            matches = sections.get((lesson, heading), [])
            if occurrence >= len(matches) or not matches[occurrence]:
                raise ValueError(f"{ref}: transcript heading missing in this edition: {heading}")
            transcript = " ".join(matches[occurrence])
            transcripts[ref] = re.sub(r"(?<=\w)- (?=[a-zäöüß])", "", transcript)
    return transcripts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_pdf", type=Path)
    parser.add_argument("private_output", type=Path)
    args = parser.parse_args()
    transcripts = import_transcripts(args.source_pdf)
    args.private_output.write_text(json.dumps(transcripts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Imported {len(transcripts)} private tracks.")


if __name__ == "__main__":
    main()

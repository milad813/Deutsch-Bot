"""Copy the few Starten-Wir A1 L1 tracks the pack uses into MEDIA_ROOT.

Personal use only: book audio is never committed. Run from the repo root:
    .venv/Scripts/python.exe scripts/import_starten_a1_media.py
"""
import os
import shutil
import sys
from pathlib import Path

SOURCE = Path(r"D:\Deutsch\Starten wir\A1\Bücher")
DEST = Path(os.environ.get("MEDIA_ROOT", Path(__file__).resolve().parent.parent / "media"))

TRACKS = [
    ("Kursbuch", "Lek 1/Track 01 Lektion 01 Starten wir 1_2.mp3", "starten_a1/kb/l01/01-starten-wir.mp3"),
    ("Kursbuch", "Lek 1/Track 03 Lektion 01 A1.mp3", "starten_a1/kb/l01/03-a1.mp3"),
    ("Kursbuch", "Lek 1/Track 20 Lektion 01 C2.mp3", "starten_a1/kb/l01/20-c2.mp3"),
    ("Kursbuch", "Lek 1/Track 25 Lektion 01 D4.mp3", "starten_a1/kb/l01/25-d4.mp3"),
    ("Arbeitsbuch", "Lek 1/Track 01 Lektion 01 A3b.mp3", "starten_a1/ab/l01/01-a3b.mp3"),
    ("Kursbuch", "Lek 2/Track 29 Lektion 02 Starten wir 2.mp3", "starten_a1/kb/l02/29-starten-wir.mp3"),
    ("Kursbuch", "Lek 2/Track 30 Lektion 02 A1_2.mp3", "starten_a1/kb/l02/30-a1-2.mp3"),
    ("Kursbuch", "Lek 2/Track 33 Lektion 02 B4.mp3", "starten_a1/kb/l02/33-b4.mp3"),
    ("Kursbuch", "Lek 2/Track 37 Lektion 02 C4.mp3", "starten_a1/kb/l02/37-c4.mp3"),
    ("Kursbuch", "Lek 2/Track 42 Lektion 02 D8.mp3", "starten_a1/kb/l02/42-d8.mp3"),
    ("Kursbuch", "Lek 2/Track 45 Lektion 02 D12.mp3", "starten_a1/kb/l02/45-d12.mp3"),
    ("Kursbuch", "Lek 2/Track 46 Lektion 02 D15.mp3", "starten_a1/kb/l02/46-d15.mp3"),
    ("Kursbuch", "Lek 3/Track 47 Lektion 03 Starten wir 2.mp3", "starten_a1/kb/l03/47-starten-wir.mp3"),
    ("Kursbuch", "Lek 3/Track 48 Lektion 03 A1.mp3", "starten_a1/kb/l03/48-a1.mp3"),
    ("Kursbuch", "Lek 3/Track 53 Lektion 03 A11.mp3", "starten_a1/kb/l03/53-a11.mp3"),
    ("Kursbuch", "Lek 3/Track 56 Lektion 03 B7.mp3", "starten_a1/kb/l03/56-b7.mp3"),
    ("Kursbuch", "Lek 3/Track 61 Lektion 03 C6.mp3", "starten_a1/kb/l03/61-c6.mp3"),
    ("Kursbuch", "Lek 3/Track 64 Lektion 03 D3.mp3", "starten_a1/kb/l03/64-d3.mp3"),
    ("Kursbuch", "Lek 3/Track 67 Lektion 03 D10.mp3", "starten_a1/kb/l03/67-d10.mp3"),
    ("Kursbuch", "Lek 4/Track 69 Lektion 04 Starten wir 1_2.mp3", "starten_a1/kb/l04/69-starten-wir.mp3"),
    ("Kursbuch", "Lek 4/Track 70 Lektion 04 A1.mp3", "starten_a1/kb/l04/70-a1.mp3"),
    ("Kursbuch", "Lek 4/Track 75 Lektion 04 A11.mp3", "starten_a1/kb/l04/75-a11.mp3"),
    ("Kursbuch", "Lek 4/Track 79 Lektion 04 B2_3.mp3", "starten_a1/kb/l04/79-b2-3.mp3"),
    ("Kursbuch", "Lek 4/Track 84 Lektion 04 B10_11.mp3", "starten_a1/kb/l04/84-b10-11.mp3"),
    ("Kursbuch", "Lek 4/Track 86 Lektion 04 C6.mp3", "starten_a1/kb/l04/86-c6.mp3"),
    ("Kursbuch", "Lek 4/Track 87 Lektion 04 C8_9.mp3", "starten_a1/kb/l04/87-c8-9.mp3"),
    ("Kursbuch", "Lek 5/Track 88 Lektion 05 Starten wir 3.mp3", "starten_a1/kb/l05/88-starten-wir.mp3"),
    ("Kursbuch", "Lek 5/Track 89 Lektion 05 A9.mp3", "starten_a1/kb/l05/89-a9.mp3"),
    ("Kursbuch", "Lek 5/Track 91 Lektion 05 B5.mp3", "starten_a1/kb/l05/91-b5.mp3"),
    ("Kursbuch", "Lek 5/Track 95 Lektion 05 C5_6.mp3", "starten_a1/kb/l05/95-c5-6.mp3"),
    ("Kursbuch", "Lek 5/Track 97 Lektion 05 D2_3.mp3", "starten_a1/kb/l05/97-d2-3.mp3"),
    ("Kursbuch", "Lek 5/Track 98 Lektion 05 D10.mp3", "starten_a1/kb/l05/98-d10.mp3"),
    ("Kursbuch", "Lek 5/Track 99 Lektion 05 D11.mp3", "starten_a1/kb/l05/99-d11.mp3"),
    ("Kursbuch", "Lek 6/Track 03 Lektion 06 Starten wir 1.mp3", "starten_a1/kb/l06/03-starten-wir.mp3"),
    ("Kursbuch", "Lek 6/Track 05 Lektion 06 A2_3.mp3", "starten_a1/kb/l06/05-a2-3.mp3"),
    ("Kursbuch", "Lek 6/Track 06 Lektion 06 B2.mp3", "starten_a1/kb/l06/06-b2.mp3"),
    ("Kursbuch", "Lek 6/Track 08 Lektion 06 C2 C5.mp3", "starten_a1/kb/l06/08-c2-c5.mp3"),
    ("Kursbuch", "Lek 6/Track 09 Lektion 06 C4.mp3", "starten_a1/kb/l06/09-c4.mp3"),
    ("Kursbuch", "Lek 6/Track 10 Lektion 06 C6.mp3", "starten_a1/kb/l06/10-c6.mp3"),
    ("Kursbuch", "Lek 6/Track 11 Lektion 06 C7.mp3", "starten_a1/kb/l06/11-c7.mp3"),
    ("Kursbuch", "Lek 6/Track 13 Lektion 06 C12.mp3", "starten_a1/kb/l06/13-c12.mp3"),
    ("Kursbuch", "Lek 7/Track 14 Lektion 07 Starten wir 1.mp3", "starten_a1/kb/l07/14-starten-wir.mp3"),
    ("Kursbuch", "Lek 7/Track 16 Lektion 07 A2.mp3", "starten_a1/kb/l07/16-a2.mp3"),
    ("Kursbuch", "Lek 7/Track 19 Lektion 07 A7_8.mp3", "starten_a1/kb/l07/19-a7-8.mp3"),
    ("Kursbuch", "Lek 7/Track 21 Lektion 07 B10_11.mp3", "starten_a1/kb/l07/21-b10-11.mp3"),
    ("Kursbuch", "Lek 7/Track 23 Lektion 07 B14.mp3", "starten_a1/kb/l07/23-b14.mp3"),
    ("Kursbuch", "Lek 7/Track 24 Lektion 07 C2.mp3", "starten_a1/kb/l07/24-c2.mp3"),
    ("Kursbuch", "Lek 7/Track 27 Lektion 07 D6_7.mp3", "starten_a1/kb/l07/27-d6-7.mp3"),
    ("Kursbuch", "Lek 8/Track 29 Lektion 08 A1.mp3", "starten_a1/kb/l08/29-a1.mp3"),
    ("Kursbuch", "Lek 8/Track 31 Lektion 08 B2.mp3", "starten_a1/kb/l08/31-b2.mp3"),
    ("Kursbuch", "Lek 8/Track 33 Lektion 08 B7 B9.mp3", "starten_a1/kb/l08/33-b7-b9.mp3"),
    ("Kursbuch", "Lek 8/Track 35 Lektion 08 C1.mp3", "starten_a1/kb/l08/35-c1.mp3"),
    ("Kursbuch", "Lek 8/Track 37 Lektion 08 C8_9.mp3", "starten_a1/kb/l08/37-c8-9.mp3"),
    ("Kursbuch", "Lek 8/Track 39 Lektion 08 D6.mp3", "starten_a1/kb/l08/39-d6.mp3"),
    ("Kursbuch", "Lek 8/Track 40 Lektion 08 D7.mp3", "starten_a1/kb/l08/40-d7.mp3"),
    ("Kursbuch", "Lek 9/Track 41 Lektion 09 Starten wir 2.mp3", "starten_a1/kb/l09/41-starten-wir.mp3"),
    ("Kursbuch", "Lek 9/Track 42 Lektion 09 A1.mp3", "starten_a1/kb/l09/42-a1.mp3"),
    ("Kursbuch", "Lek 9/Track 46 Lektion 09 B2.mp3", "starten_a1/kb/l09/46-b2.mp3"),
    ("Kursbuch", "Lek 9/Track 47 Lektion 09 B4_5.mp3", "starten_a1/kb/l09/47-b4-5.mp3"),
    ("Kursbuch", "Lek 9/Track 50 Lektion 09 C2_3.mp3", "starten_a1/kb/l09/50-c2-3.mp3"),
    ("Kursbuch", "Lek 9/Track 51 Lektion 09 C7_8.mp3", "starten_a1/kb/l09/51-c7-8.mp3"),
    ("Kursbuch", "Lek 10/Track 52 Lektion 10 Starten wir 1.mp3", "starten_a1/kb/l10/52-starten-wir.mp3"),
    ("Kursbuch", "Lek 10/Track 54 Lektion 10 A1.mp3", "starten_a1/kb/l10/54-a1.mp3"),
    ("Kursbuch", "Lek 10/Track 58 Lektion 10 B2_3.mp3", "starten_a1/kb/l10/58-b2-3.mp3"),
    ("Kursbuch", "Lek 10/Track 60 Lektion 10 C5 C7.mp3", "starten_a1/kb/l10/60-c5-c7.mp3"),
    ("Kursbuch", "Lek 10/Track 61 Lektion 10 C8.mp3", "starten_a1/kb/l10/61-c8.mp3"),
    ("Kursbuch", "Lek 11/Track 62 Lektion 11 Starten wir 3.mp3", "starten_a1/kb/l11/62-starten-wir.mp3"),
    ("Kursbuch", "Lek 11/Track 63 Lektion 11 A1_2.mp3", "starten_a1/kb/l11/63-a1-2.mp3"),
    ("Kursbuch", "Lek 11/Track 67 Lektion 11 B7.mp3", "starten_a1/kb/l11/67-b7.mp3"),
    ("Kursbuch", "Lek 11/Track 68 Lektion 11 C2 C5.mp3", "starten_a1/kb/l11/68-c2-c5.mp3"),
    ("Kursbuch", "Lek 11/Track 71 Lektion 11 D2.mp3", "starten_a1/kb/l11/71-d2.mp3"),
    ("Kursbuch", "Lek 11/Track 74 Lektion 11 D6_7.mp3", "starten_a1/kb/l11/74-d6-7.mp3"),
    ("Kursbuch", "Lek 12/Track 76 Lektion 12 Starten wir 1_4.mp3", "starten_a1/kb/l12/76-starten-wir.mp3"),
    ("Kursbuch", "Lek 12/Track 77 Lektion 12 A5.mp3", "starten_a1/kb/l12/77-a5.mp3"),
    ("Kursbuch", "Lek 12/Track 78 Lektion 12 B5_6.mp3", "starten_a1/kb/l12/78-b5-6.mp3"),
    ("Kursbuch", "Lek 12/Track 83 Lektion 12 C1.mp3", "starten_a1/kb/l12/83-c1.mp3"),
    ("Kursbuch", "Lek 12/Track 84 Lektion 12 C7.mp3", "starten_a1/kb/l12/84-c7.mp3"),
]


def main() -> int:
    copied, skipped = 0, 0
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from apps.curriculum.content.a1_audio import WORKBOOK_TRACKS

    workbook_tracks = [
        ("Arbeitsbuch", f"Lek {lesson}/{original}", f"starten_a1/ab/l{lesson:02d}/{output}")
        for (lesson, _), (_, original, output) in WORKBOOK_TRACKS.items()
    ]
    for book, relative, target in [*TRACKS, *workbook_tracks]:
        source = SOURCE / book / "Audio" / relative
        destination = DEST / target
        if not source.exists():
            print(f"missing source: {source}")
            continue
        if destination.exists() and destination.stat().st_size == source.stat().st_size:
            skipped += 1
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        copied += 1
        print(f"copied {source.name} -> {destination}")
    print(f"done: {copied} copied, {skipped} already present, root={DEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""D-252: index the shop-day photos/videos WITHOUT looking at each one.

Drop the Google Photos download (zip or files) into  <TPQI_Data>/media/inbox/  then run

    "$PY" scripts/media_index.py ~/Desktop/TPQI_Data [--clock-offset-h 1]

It reads each file's own timestamp (exiftool), adds the phone-clock offset (+1 h: the phone ran
1 h behind KKTC — proven by the dB-meter stamps vs the app's installation stamps, D-250), assigns
it to the motor whose session-log window contains it, and writes
  media/manifest.json                    every file: raw time, KKTC time, motor (or unassigned)
  media/contact_<motor>.jpg              ONE numbered contact sheet per motor (videos: 4 frames)
Originals are never modified (zips are extracted to inbox/<zip name>/). The contact sheets are what
gets looked at, so a few hundred photos cost a handful of small images, not hundreds.
"""
from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

KKTC = timezone(timedelta(hours=3))
IMG = {".jpg", ".jpeg", ".png", ".heic", ".webp"}
VID = {".mp4", ".mov", ".3gp", ".mkv"}
MARGIN = timedelta(minutes=10)


def windows(data: Path) -> dict:
    out = {}
    for d in sorted(data.glob("*#*")):
        log = d / "session_log.txt"
        if not log.exists():
            continue
        day = d.name[:8]
        ts = [datetime.fromisoformat(ln[1:26]) for ln in log.read_text(errors="replace").splitlines()
              if ln.startswith("[") and ln[1:26].replace("-", "")[:8] == day[4:] + day[2:4] + day[:2]]
        if ts:
            out[d.name] = (min(ts) - MARGIN, max(ts) + MARGIN)
    return out


def taken(meta: dict, offset_h: float, video: bool):
    for k in ("DateTimeOriginal", "CreateDate", "MediaCreateDate"):
        v = meta.get(k)
        if not v or v.startswith("0000"):
            continue
        try:
            t = datetime.strptime(v[:19], "%Y:%m:%d %H:%M:%S")
        except ValueError:
            continue
        # QuickTime dates (videos) are UTC; EXIF photo dates are phone-local
        t = t.replace(tzinfo=timezone.utc).astimezone(KKTC) if video else t.replace(tzinfo=KKTC)
        return v, t + timedelta(hours=offset_h), k
    return None, None, "no embedded date"


def main(root: Path, offset_h: float) -> int:
    media, inbox = root / "media", root / "media" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    for z in inbox.glob("*.zip"):
        dest = inbox / z.stem
        if not dest.exists():
            with zipfile.ZipFile(z) as zf:
                for n in zf.namelist():                       # no path escapes
                    if not (Path(n).is_absolute() or ".." in Path(n).parts):
                        zf.extract(n, dest)
    files = [p for p in inbox.rglob("*") if p.suffix.lower() in IMG | VID]
    if not files:
        print(f"no photos/videos in {inbox}")
        return 1
    meta = json.loads(subprocess.run(["exiftool", "-json", "-DateTimeOriginal", "-CreateDate", "-MediaCreateDate",
                                      "-Duration#", *map(str, files)], capture_output=True, text=True).stdout or "[]")
    win = windows(root / "data")
    rows = []
    for m in meta:
        raw, t, src = taken(m, offset_h, Path(m["SourceFile"]).suffix.lower() in VID)
        motor = next((k for k, (a, b) in win.items() if t and a <= t <= b), "unassigned")
        rows.append({"file": str(Path(m["SourceFile"]).relative_to(inbox)), "raw_time": raw, "time_source": src,
                     "kktc_time": t.isoformat() if t else None, "motor": motor,
                     "kind": "video" if Path(m["SourceFile"]).suffix.lower() in VID else "photo",
                     "duration_s": m.get("Duration")})
    rows.sort(key=lambda r: (r["motor"], r["kktc_time"] or ""))
    thumbs = media / "thumbs"
    thumbs.mkdir(exist_ok=True)
    for i, r in enumerate(rows, 1):
        r["n"] = i
        src = inbox / r["file"]
        if r["kind"] == "photo":
            subprocess.run(["convert", f"{src}[0]", "-auto-orient", "-thumbnail", "320x320",
                            str(thumbs / f"{i:04d}.jpg")], capture_output=True)
        else:   # 4 evenly spaced frames tiled into one thumbnail
            dur = float(r["duration_s"] or 8)
            fps = f"fps=4/{max(dur, 1):.2f},scale=160:-1,tile=2x2"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-vf", fps, "-frames:v", "1",
                            str(thumbs / f"{i:04d}.jpg")], capture_output=True)
    for motor in sorted({r["motor"] for r in rows}):
        sel = [r for r in rows if r["motor"] == motor and (thumbs / f"{r['n']:04d}.jpg").exists()]
        args = []
        for r in sel:
            args += ["-label", f"#{r['n']} {(r['kktc_time'] or '')[11:16]}{' VIDEO' if r['kind'] == 'video' else ''}",
                     str(thumbs / f"{r['n']:04d}.jpg")]
        for k in range(0, len(args), 2 * 30):                 # ≤ 30 tiles per sheet
            out = media / f"contact_{motor.replace('#', '_')}_{k // 60 + 1}.jpg"
            subprocess.run(["montage", *args[k:k + 60], "-tile", "6x", "-geometry", "240x240+4+4",
                            "-pointsize", "14", str(out)], capture_output=True)
    (media / "manifest.json").write_text(json.dumps({"clock_offset_h": offset_h, "files": rows}, indent=2))
    counts: dict = {}
    for r in rows:
        counts[r["motor"]] = counts.get(r["motor"], 0) + 1
    print(json.dumps(counts, indent=1), f"\nmanifest + contact sheets in {media}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    off = 1.0
    if "--clock-offset-h" in a:
        i = a.index("--clock-offset-h")
        off = float(a[i + 1])
        del a[i:i + 2]
    sys.exit(main(Path(a[0] if a else Path.home() / "Desktop/TPQI_Data").expanduser(), off))

"""Cut the raw recording into the demo video, with narration and captions.

Usage, from this folder: python edit.py TAKE_DIR VOICE_DIR OUT.mp4
(ffmpeg 7 or later, with libass, on PATH)
"""
import json, re, shutil, subprocess, sys, wave
from pathlib import Path

FFMPEG = shutil.which("ffmpeg") or sys.exit("ffmpeg is not on PATH")
take, voice, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
E = json.loads((take / "events.json").read_text())
lines = json.loads((Path(__file__).parent / "lines.json").read_text(encoding="utf-8"))
lines = {k: v if isinstance(v, str) else v["show"] for k, v in lines.items()}   # captions show this
length = {}
for k in lines:
    with wave.open(str(voice / f"{k}.wav")) as w:
        length[k] = w.getnframes() / w.getframerate()

def shortened(seconds):
    m, s = divmod(round(seconds), 60)
    return f"Reading took {m} min {s} s in this recording, shortened"
# (source, start, end, narration, label shown for the first seconds)
segments = [
    ("title", 0, 3.0, None, None),
    ("raw", E["start_shown"], E["click_clean"], "01_start", None),
    ("raw", E["click_clean"], E["click_clean"] + 9.5, "02_upload", None),
    ("raw", E["decision_shown"] - 6, E["checks_shown"], "03_reading", shortened(E["decision_shown"] - E["click_clean"])),
    ("raw", E["checks_shown"], E["officer_form"], "04_checks", None),
    ("raw", E["officer_form"], E["click_another"], "05_approve", None),
    ("raw", E["click_another"], E["click_tampered"] + 4.8, "06_tampered", None),
    ("raw", E["review_shown"] - 3, E["values_shown"], "07_review", shortened(E["review_shown"] - E["click_tampered"])),
    ("raw", E["values_shown"], E["click_decline"], "08_values", None),
    ("raw", E["click_decline"], E["end"], ("09_decline", E["declined_shown"] + 0.4), None),
    ("card", 0, 10.5, "10_close", None),
]

# Raw pieces must not overlap or run backwards; narration must not overlap.
raw = [(a, b) for src, a, b, *_ in segments if src == "raw"]
for (a1, b1), (a2, b2) in zip(raw, raw[1:]):
    assert b1 > a1 and a2 >= b1 - 0.01, f"raw pieces overlap: {a1}-{b1} then {a2}-{b2}"
t, placed = 0.0, []
for src, a, b, key, label in segments:
    if isinstance(key, tuple):              # narration waits for an event inside the piece
        key, at = key; placed.append((key, t + at - a))
    elif key:
        placed.append((key, t + 0.35))
    t += b - a
total = t
for (k1, s1), (k2, s2) in zip(placed, placed[1:]):
    assert s1 + length[k1] + 0.25 <= s2, f"narration {k1} runs into {k2} by {s1 + length[k1] + 0.25 - s2:.2f}s"
assert placed[-1][1] + length[placed[-1][0]] <= total, "closing narration runs past the end"

# Captions: one cue per sentence or clause, timed by length of text.
def chunks(text, limit=72):
    parts = re.split(r"(?<=[.,:])\s+", text)
    merged = []
    for p in parts:
        if merged and len(merged[-1]) + 1 + len(p) <= limit and not merged[-1].endswith("."):
            merged[-1] += " " + p
        else:
            merged.append(p)
    return merged

def stamp(s):
    ms = round(s * 1000); return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"

cues = []
for key, start in placed:
    parts = chunks(lines[key]); weights = [len(p) + 8 for p in parts]
    at = start
    for p, w in zip(parts, weights):
        d = length[key] * w / sum(weights)
        cues.append((at, at + d, p)); at += d
srt = out.with_suffix(".srt")
srt.write_text("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(cues, 1)), encoding="utf-8")

FONT = "C\\:/Windows/Fonts/calibrib.ttf"
inputs = ["-i", str(take / "raw.webm"), "-loop", "1", "-i", str(take / "title.png"), "-loop", "1", "-i", str(take / "card.png")]
for key, _ in placed:
    inputs += ["-i", str(voice / f"{key}.wav")]
graph, names = [], []
for i, (src, a, b, key, label) in enumerate(segments):
    if src == "raw":
        chain = (f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS,fps=30,scale=1920:928,"
                 f"pad=1920:1080:0:0:color=0x14213D")
        if label:
            chain += (f",drawtext=fontfile='{FONT}':text='{label}':fontsize=34:fontcolor=white:"
                      f"box=1:boxcolor=0x14213D@0.88:boxborderw=18:x=w-tw-46:y=40:enable='lt(t,4.5)'")
    else:
        n = 1 if src == "title" else 2
        chain = f"[{n}:v]trim=duration={b - a:.3f},setpts=PTS-STARTPTS,fps=30,scale=1920:1080"
    graph.append(chain + f",setsar=1,format=yuv420p[v{i}]"); names.append(f"[v{i}]")
graph.append("".join(names) + f"concat=n={len(names)}:v=1:a=0[cat]")
style = "FontName=Calibri,FontSize=15,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=0,Shadow=0,Alignment=2,MarginV=14"
srt_path = srt.as_posix()      # relative: a drive colon breaks the filter
assert ":" not in srt_path, "run from the output folder"
graph.append(f"[cat]subtitles='{srt_path}':force_style='{style}'[vout]")
for j, (key, start) in enumerate(placed):
    ms = round(start * 1000)
    graph.append(f"[{3 + j}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{j}]")
graph.append("".join(f"[a{j}]" for j in range(len(placed))) + f"amix=inputs={len(placed)}:normalize=0,apad,atrim=duration={total:.3f},loudnorm=I=-16:TP=-1.5[aout]")
script = out.with_suffix(".filter.txt"); script.write_text(";\n".join(graph), encoding="utf-8")

cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *inputs, "-/filter_complex", str(script),
       "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)]
subprocess.run(cmd, check=True)
print(f"wrote {out} ({total:.1f}s); narration starts:", {k: round(s, 1) for k, s in placed})

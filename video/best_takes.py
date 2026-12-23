"""Synthesize each narration line N times; keep the take whose Whisper transcript best matches the script.

Usage: python best_takes.py VOICE.onnx lines.json OUT_DIR TAKES   (needs piper-tts and faster-whisper)
Writes OUT_DIR/<line>.wav and OUT_DIR/lengths.json, the same files as narrate.py."""
import json, re, shutil, sys, wave, difflib
from pathlib import Path
from piper import PiperVoice, SynthesisConfig
from faster_whisper import WhisperModel
voice, lines_path, out, n = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4])
lines = json.loads(lines_path.read_text(encoding="utf-8"))
v = PiperVoice.load(voice); m = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("-", " ")).split()
out.mkdir(exist_ok=True); tmp = out / "_takes"; tmp.mkdir(exist_ok=True); lengths = {}
for key, text in lines.items():
    say = text if isinstance(text, str) else text["say"]; best = None
    for k in range(n):
        f = tmp / f"{key}_{k}.wav"
        with wave.open(str(f), "wb") as w: v.synthesize_wav(say, w, syn_config=SynthesisConfig(length_scale=1.05))
        heard = " ".join(s.text for s in m.transcribe(str(f), language="en")[0])
        score = difflib.SequenceMatcher(None, norm(say), norm(heard)).ratio()
        if best is None or score > best[0]: best = (score, f, heard)
    shutil.copy(best[1], out / f"{key}.wav")
    with wave.open(str(out / f"{key}.wav")) as w: lengths[key] = round(w.getnframes() / w.getframerate(), 2)
    print(f"{key}: {best[0]:.3f} {lengths[key]}s  heard: {best[2].strip()}")
shutil.rmtree(tmp); (out / "lengths.json").write_text(json.dumps(lengths, indent=1))

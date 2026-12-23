# Demo video

[demo.mp4](demo.mp4) is the 2-minute demo of AraSure for the championship entry: 1920 × 1080, narrated, with captions burned in. [demo.srt](demo.srt) has the same captions as a separate file, for upload sites.

It is a real recording of the web screen, made by a headless browser while the agent, BankDoc AI and Ollama ran on a laptop. Two things were changed afterwards, and the video says so on screen:

- **Waiting is cut.** Reading the documents took 1 min 55 s and 2 min 14 s in this recording (23 December 2026) (the screen recorder competes for the processor; without it, about 1 minute). A label shows the real time at each cut.
- **The voice is synthetic.** It is [Piper](https://github.com/OHF-Voice/piper1-gpl) with the `en_US-ljspeech-high` voice, which is public domain (dataset and model). Voices trained on research-only or non-commercial data, such as `lessac` and `ryan`, were not used.

Each line was synthesised three times and the take Whisper (`small.en`) transcribed most accurately was kept, because Piper's output varies from run to run. The finished video was then transcribed and compared with [lines.json](lines.json): 96% of words matched. The differences are numbers written as digits, "debt" heard as "deck" (it was heard correctly when that line was checked on its own), and the product name, which Whisper does not know (it wrote "our issuer").

## Making it again

With the three services running (see the main README) and one application already run, so the models are loaded:

```bash
# 1. Record (about 6 minutes). Writes take/raw.webm, take/events.json and the two cards.
uv run --with playwright python video/record.py video/take        # first time: uv run --with playwright playwright install chromium

# 2. Narration, one WAV per line of lines.json (narrate.py makes one take per line;
#    best_takes.py makes three and keeps the clearest, as used here). Download the voice first:
#    https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/ljspeech/high
uv run --with piper-tts --with faster-whisper python video/best_takes.py en_US-ljspeech-high.onnx video/lines.json video/voice 3

# 3. Cut, add the narration and captions (needs ffmpeg 7+ on PATH). Run from this folder.
cd video && python edit.py take voice demo.mp4

# 4. Optional: check the narration is intelligible.
uv run --with faster-whisper python transcribe.py demo.mp4 lines.json
```

`lines.json` holds the narration; a line can give separate `say` and `show` text where the voice needs a respelling. `title.html` and `card.html` are the opening and closing cards. `edit.py` refuses to build if a narration line would run into the next one.

To narrate it yourself instead, record over [demo.srt](demo.srt), or replace the files in `voice/` with your own recordings of the same lines and run step 3 again.

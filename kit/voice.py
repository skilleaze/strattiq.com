"""Muneez voice track for the daily explainer (free, local Chatterbox clone).
Usage (run inside the chatterbox venv): python voice.py <script.json> <ref.wav> <out_dir>
script.json = ["line 1", "line 2", ...]  (write STRATTIQ normally; it is spoken as "Stratik")
Writes out_dir/voice.wav, starts.json (line start seconds), words.json (word timings via faster-whisper, run with system python3 afterwards: python3 voice.py --words <out_dir>)."""
import json, sys, os, re, subprocess

def say(t):
    t = t.replace("STRATTIQ", "Stratik").replace("Strattiq", "Stratik")
    t = re.sub(r"(\d+)\.(\d+)", lambda m: f"{m.group(1)} point {' '.join(m.group(2))}", t)
    return t

if sys.argv[1] == "--words":
    out = sys.argv[2]
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    import numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", out + "/voice.wav", "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(audio, word_timestamps=True, language="en")
    W = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
    # merge split tokens like "5" ".6" or "follow" "-ups"
    M = []
    for w in W:
        if M and (w["w"][:1] in ".-" or re.match(r"^\.\d", w["w"])):
            M[-1]["w"] += w["w"] if w["w"][0] == "." else " " + w["w"][1:]; M[-1]["e"] = w["e"]
        else: M.append(w)
    for w in M: w["w"] = w["w"].replace("Stratik", "STRATTIQ").replace("Stratic", "STRATTIQ")
    json.dump(M, open(out + "/words.json", "w")); print(" ".join(w["w"] for w in M)); sys.exit()

import torch, torchaudio
from chatterbox.tts import ChatterboxTTS
lines = json.load(open(sys.argv[1])); REF = sys.argv[2]; out = sys.argv[3]; os.makedirs(out, exist_ok=True)
m = ChatterboxTTS.from_pretrained(device="cpu")
parts, starts, t = [], [], 0.0
for i, l in enumerate(lines):
    torch.manual_seed(7)
    w = m.generate(say(l), audio_prompt_path=REF, exaggeration=0.55, cfg_weight=0.45)
    raw = f"{out}/l{i:02d}.wav"; torchaudio.save(raw, w, m.sr)
    trim = f"{out}/s{i:02d}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.28",
                    "-ar", "24000", "-ac", "1", trim], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", trim], capture_output=True, text=True).stdout)
    starts.append(round(t, 3)); t += d; parts.append(trim); print("line", i, round(d, 2), flush=True)
open(f"{out}/cat.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{out}/cat.txt", f"{out}/voice.wav"], check=True)
json.dump(starts, open(f"{out}/starts.json", "w")); print("voice", round(t, 2), "s")

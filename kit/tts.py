"""Free voice: Chatterbox (open source) speaking each line, cloned from kit/voice/ref.wav when it exists.
Usage: python tts.py jobs.json   (jobs = [{"text": ..., "out": ...}])"""
import json, os, sys, torch, torchaudio
from chatterbox.tts import ChatterboxTTS
torch.set_num_threads(os.cpu_count() or 2)
ref = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", "ref.wav")
m = ChatterboxTTS.from_pretrained(device="cpu")
for j in json.load(open(sys.argv[1])):
    kw = {"audio_prompt_path": ref} if os.path.exists(ref) else {}
    wav = m.generate(j["text"], exaggeration=float(os.environ.get("EXAG", ".5")), cfg_weight=float(os.environ.get("CFG", ".5")), **kw)
    torchaudio.save(j["out"], wav, m.sr)
    print("said", os.path.basename(j["out"]), round(wav.shape[-1] / m.sr, 1), "s", flush=True)

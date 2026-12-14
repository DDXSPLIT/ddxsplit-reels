import numpy as np, wave
from piper import PiperVoice, SynthesisConfig
LINE = "Same hormone, opposite failure. Here's how the exam tells ess eye eh dee aitch, dee eye, and primary polydipsia apart."
cands = [('ryan', 'voices/en-us-ryan-high.onnx', None), ('lessac', 'voices/en-us-lessac-medium.onnx', None)]
for sid in (0, 13, 92, 300, 600, 850):
    cands.append((f'libritts{sid}', 'voices/en-us-libritts-high.onnx', sid))
SR = 22050; out = []
def synth(v, txt, cfg):
    a = np.concatenate([c.audio_int16_array for c in v.synthesize(txt, syn_config=cfg)]).astype(np.float32)
    sr = v.config.sample_rate
    if sr != SR:  # simple resample
        n = int(len(a) * SR / sr); a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)
    return a
cache = {}
for i, (name, path, sid) in enumerate(cands, 1):
    v = cache.setdefault(path, PiperVoice.load(path))
    cfg = SynthesisConfig(speaker_id=sid, length_scale=1.12, noise_scale=0.6, noise_w_scale=0.8)
    num = ['one','two','three','four','five','six','seven','eight'][i - 1]
    a = np.concatenate([synth(v, f"Voice {num}.", cfg), np.zeros(int(SR * 0.4)), synth(v, LINE, cfg)])
    a = a / max(1, np.abs(a).max()) * 26000
    beep = (np.sin(2 * np.pi * 880 * np.arange(int(SR * 0.12)) / SR) * 6000)
    out += [beep, np.zeros(int(SR * 0.35)), a, np.zeros(int(SR * 0.9))]
    print(i, name)
audio = np.concatenate(out).astype(np.int16)
with wave.open('voice_samples.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(audio.tobytes())

import wave, json, numpy as np
from piper import PiperVoice, SynthesisConfig
v=PiperVoice.load('voices/en-us-ryan-high.onnx')
cfg=SynthesisConfig(length_scale=1.08, noise_scale=0.6, noise_w_scale=0.7)
segs=[("hook","Same hormone. Opposite failure."),
      ("siadh","In ess eye eh dee aitch, the water gate is stuck open."),
      ("di","In dee eye, it's stuck shut."),
      ("split","That gate is the splitpoint.")]
sr=v.config.sample_rate; out=[]; t=0.35; timing=[]
gap={"hook":0.30,"siadh":0.25,"di":0.45,"split":0.0}
lead=np.zeros(int(sr*0.35),dtype=np.int16); out.append(lead)
for k,txt in segs:
    chunks=[c.audio_int16_array for c in v.synthesize(txt,syn_config=cfg)]
    a=np.concatenate(chunks); d=len(a)/sr
    timing.append({"k":k,"t0":round(t,3),"t1":round(t+d,3),"text":txt})
    out.append(a); t+=d
    g=np.zeros(int(sr*gap[k]),dtype=np.int16); out.append(g); t+=gap[k]
a=np.concatenate(out)
with wave.open('vo.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes())
json.dump(timing,open('timing.json','w'),indent=1); print(json.dumps(timing,indent=1)); print('total',len(a)/sr)

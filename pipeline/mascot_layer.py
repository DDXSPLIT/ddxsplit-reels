"""Split as a corner co-host for any reel: sits bottom-right, reacts to timed events.
events: list of (time, kind) with kind in '?', '!', '*', 'hop'."""
import math
import mascots
from render_light import prog, back, clamp

X, Y, S = 1008, 1300, 0.66

class Layer:
    def __init__(self, events, x=X, y=Y, s=S):
        self.ev = sorted(events); self.x, self.y, self.s = x, y, s
    def draw(self, c, t):
        mood, emote, ek, arm, look, hop = 'happy', None, 0.0, None, -1.0, 0.0
        for te, kind in self.ev:
            if te > t: break
            d = t - te
            if kind == 'hop':
                if d < 0.4: hop = 22 * math.sin(math.pi * d / 0.4)
                continue
            if d < 1.6:
                emote, ek = kind, back(prog(t, te, te + 0.3)) * (1 - clamp(prog(t, te + 1.3, te + 1.6)))
                mood = {'!': 'shock', '?': 'think', '*': 'wink'}[kind]
                if kind == '!': arm = 195
                if d < 0.4: hop = 26 * math.sin(math.pi * d / 0.4)
            elif kind == '*':
                mood, emote, ek, arm = 'wink', '*', 1.0, 195
        mascots.split(c, self.x, self.y, self.s, t, mood, 0.0, look=look, arm=arm, emote=emote, emote_k=ek, hop=hop,
                      sweat=(mood == 'shock'))

import sys, re, os, importlib, pocketsphinx
src = open('align_vo.py').read().split('# display word')[0]
ns = {}; exec(src.replace("SECTIONS = importlib", "_S = importlib"), {'__name__': 'x', 'os': os, 'importlib': importlib, 're': re, 'json': None, 'sys': sys, 'Decoder': None} | ns, ns) if False else None

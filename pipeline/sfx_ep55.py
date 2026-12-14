import os
os.environ['QN']='55'
import render_ep55 as E, sfx_map
c = E.cue
sfx_map.build(E, ticks=[E.PZ['t0'] + i * E.PZ['d'] / 3 for i in range(3)], pops=[c('01', 'Comment'), E.T_REV + 0.05, E.T_END4])

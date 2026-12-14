import render_ep47 as E, sfx_map
c = E.cue
sfx_map.build(E, ticks=[c('02', 'Kentucky'), c('03', 'Tennessee')],
              pops=[c('01', 'after'), c('01', 'before'), c('02', 'heart failure'), c('02', 'volume'), c('03', 'hypertension'), c('03', 'aortic stenosis'), c('03', 'hypertrophic'), c('04', 'Thats the map')])

import render_ep48 as E, sfx_map
c = E.cue
sfx_map.build(E, ticks=[c('02', 'Aortic stenosis'), c('03', 'Hypertrophic')],
              pops=[c('01', 'squats'), c('02', 'squatting'), c('02', 'standing'), c('03', 'standing'), c('03', 'squatting'), c('04', 'HCM'), c('05', 'Thats the map')])

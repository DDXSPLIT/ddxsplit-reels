import render_ep46 as E, sfx_map
c = E.cue
sfx_map.build(E, ticks=[c('02', 'breathe in'), c('02', 'breathe out'), c('03', 'split all'), c('03', 'even wider'), c('05', 'breathe out'), c('05', 'closes')],
              pops=[c('01', 'when'), c('02', 'Totally'), c('03', 'right bundle'), c('03', 'pulmonic'), c('04', 'atrial septal'), c('05', 'left bundle'), c('05', 'aortic'), c('06', 'Thats the map')])

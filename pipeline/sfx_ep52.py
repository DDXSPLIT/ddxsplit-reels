import render_ep52 as E, sfx_map
c = E.cue
sfx_map.build(E, ticks=[c(s, w) for s, w, *_ in E.P], pops=[c('01', 'four pillars'), c('06', 'Diuretics'), c('06', 'Thats the map')])

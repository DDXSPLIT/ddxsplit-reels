import render_ep49 as E, sfx_map
c = E.cue
sfx_map.build(E, ticks=[c(s, w) for s, w, *_ in E.ROWS],
              pops=[c('01', 'five'), c('03', 'Two vessels'), c('05', 'tet spells'), c('06', 'Snowman'), c('07', 'Thats the map')])

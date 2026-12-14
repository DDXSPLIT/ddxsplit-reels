import render_ep50 as E, sfx_map
c = E.cue
sfx_map.build(E, ticks=[c('04', 'Control'), c('04', 'Prevent'), c('04', 'unstable')],
              pops=[c('02', 'Even'), c('02', 'regular'), c('03', 'Irregularly'), c('03', 'no P waves'), c('03', 'wobbly'), c('05', 'Thats A-fib')])

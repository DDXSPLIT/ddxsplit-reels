import render_ep51 as E, sfx_map
c = E.cue
sfx_map.build(E, ticks=[c('03', 'Squat'), c('04', 'Stand up'), c('05', 'Squeeze')],
              pops=[c('01', 'Three moves'), c('02', 'The rule'), c('04', 'HCM'), c('04', 'the click'), c('05', 'mitral regurgitation'), c('05', 'VSD'), c('05', 'aortic regurgitation'), c('06', 'Thats the map')])

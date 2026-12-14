"""DDx Split long video 1 - Every Heart Murmur, Explained Properly (16:9, ~12 min).
Each chapter = its own voiceover take; sections inside a chapter drive the slides.
CLIP markers: ('clip', key) inserts a real recording after that section."""
CHAPTERS = [
 ("c00", "Intro", [
  ("01", "Every heart murmur on your exam, explained properly. Not just the buzzwords, but why each one sounds the way it does, where you hear it, what makes it louder, and how it's treated. With real heart sounds."),
  ("02", "By the end, you'll be able to hear a murmur, place it on the map, and pick the right answer. Let's go."),
 ]),
 ("c01", "How to think about murmurs", [
  ("01", "First, the framework. The heart makes two normal sounds. S1 is the mitral and tricuspid valves closing. S2 is the aortic and pulmonic valves closing."),
  ("02", "Between S1 and S2 is systole, when the ventricles squeeze. Between S2 and the next S1 is diastole, when the ventricles fill."),
  ("03", "A murmur is just turbulent blood flow. So for every murmur, ask four questions. When is it: systolic or diastolic? Where is it loudest? Where does it spread? And what makes it louder or softer?"),
  ("04", "Systolic murmurs come from blood forced through a tight outflow valve, or leaking backward through a valve that should be shut. Diastolic murmurs come from a leaky outflow valve, or a tight inflow valve. And diastolic murmurs are always abnormal."),
 ]),
 ("c02", "Aortic stenosis", [
  ("01", "Aortic stenosis. The aortic valve is narrowed, so blood is forced through a small opening during systole."),
  ("02", "It sounds harsh, and it builds up then fades away: a crescendo-decrescendo murmur. It's loudest at the right upper sternal border, and it spreads to the carotids. Listen."),
  ("03", "Classic causes: age-related calcification in older patients, and a bicuspid aortic valve in younger ones. The classic triad is syncope, angina, and heart failure. The pulse is weak and late: pulsus parvus et tardus."),
  ("04", "Treatment: once it's severe or causing symptoms, replace the valve, either with a catheter, TAVR, or with surgery."),
 ]),
 ("c03", "Mitral regurgitation", [
  ("01", "Mitral regurgitation. The mitral valve doesn't close properly, so blood leaks backward into the left atrium during the whole of systole."),
  ("02", "That makes it holosystolic: a flat, blowing murmur from S1 all the way to S2. It's loudest at the apex, and it spreads to the left axilla. Listen."),
  ("03", "Causes include mitral valve prolapse, a heart attack damaging the papillary muscle, rheumatic disease, and a dilated left ventricle. Handgrip makes it louder, because it raises the pressure the leak has to fight against."),
  ("04", "Treatment: severe symptomatic regurgitation gets repaired or replaced. Repair is preferred when possible."),
 ]),
 ("c04", "VSD", [
  ("01", "A ventricular septal defect. There's a hole between the ventricles, so blood shunts from the high pressure left side to the right during systole."),
  ("02", "It's also holosystolic and harsh, but it's loudest at the left lower sternal border. Smaller holes are often louder. Listen."),
  ("03", "It's the most common congenital heart defect. Many small VSDs close on their own. Large ones can cause heart failure in infants, and if left too long, Eisenmenger syndrome, where the shunt reverses and the child turns blue. Large defects are closed surgically."),
 ]),
 ("c05", "Mitral valve prolapse", [
  ("01", "Mitral valve prolapse. The leaflets are floppy, and they bulge back into the atrium during systole."),
  ("02", "The key sound is a mid-systolic click, as the leaflets snap tight, often followed by a late systolic murmur of regurgitation. Listen for the click."),
  ("03", "Here's the exam trick. Anything that makes the heart smaller, like standing or Valsalva, makes the click come earlier. Squatting pushes it later. It's linked to Marfan syndrome, Ehlers-Danlos, and polycystic kidney disease. Most people just need reassurance."),
 ]),
 ("c06", "Hypertrophic cardiomyopathy", [
  ("01", "Hypertrophic cardiomyopathy. The septum is so thick that it blocks the outflow of the left ventricle during systole."),
  ("02", "It's a harsh systolic murmur at the left lower sternal border, and unlike aortic stenosis, it doesn't spread to the carotids."),
  ("03", "The key is the maneuvers. Less blood in the heart makes the obstruction worse. So standing and Valsalva make it louder, while squatting and leg raise make it softer. That's the opposite of almost every other murmur."),
  ("04", "It's the classic cause of sudden death in young athletes. Treat with a beta blocker, avoid dehydration, and place a defibrillator in high risk patients."),
 ]),
 ("c07", "Aortic regurgitation", [
  ("01", "Now diastolic murmurs. Remember: always abnormal. Aortic regurgitation. The aortic valve leaks, so blood falls back into the left ventricle right after S2."),
  ("02", "It's a high pitched, blowing, decrescendo murmur, starting right after S2, best heard leaning forward at the left sternal border."),
  ("03", "Because so much blood flows back, the pulse pressure is wide, with bounding, water hammer pulses and a head that bobs with each heartbeat. Causes include a dilated aortic root, endocarditis, and a bicuspid valve. Severe symptomatic regurgitation means valve replacement."),
 ]),
 ("c08", "Mitral stenosis", [
  ("01", "Mitral stenosis. The mitral valve is narrowed, so the left ventricle struggles to fill during diastole."),
  ("02", "You hear an opening snap after S2, then a low pitched, rumbling murmur at the apex. The tighter the valve, the closer the snap comes to S2."),
  ("03", "The cause is almost always rheumatic fever. The left atrium gets huge, which leads to atrial fibrillation, clots, and sometimes a hoarse voice. Treat with balloon valvotomy, and anticoagulate if there's atrial fibrillation."),
 ]),
 ("c09", "Right side and shunts", [
  ("01", "A few more that show up. Pulmonic stenosis is a systolic ejection murmur at the left upper sternal border, often with a click. It's common in Noonan syndrome. Listen."),
  ("02", "An atrial septal defect gives a soft systolic flow murmur, plus the famous fixed split S2: the split doesn't change with breathing."),
  ("03", "A patent ductus arteriosus gives a continuous, machine-like murmur under the left collarbone. It's linked to congenital rubella. Indomethacin closes it, and prostaglandin keeps it open."),
 ]),
 ("c10", "Innocent murmurs", [
  ("01", "And finally, the one that's harmless. A Still's murmur. A short, musical, vibrating murmur at the left lower sternal border in a healthy child. It gets softer when the child stands up. Listen."),
  ("02", "No symptoms, normal pulses, a normal S2, and no diastolic component. That means reassurance, not an echo."),
 ]),
 ("c11", "Maneuvers summary", [
  ("01", "Let's put the maneuvers together. One rule: more blood in the heart makes most murmurs louder."),
  ("02", "Squatting and leg raise bring more blood back: most murmurs get louder, except HCM, which gets softer, and the click of mitral prolapse, which comes later."),
  ("03", "Standing and Valsalva do the opposite: most murmurs get softer, but HCM gets louder, and the click comes earlier."),
  ("04", "Handgrip raises afterload: backward leaks get louder, so mitral regurgitation, VSD, and aortic regurgitation. And forward murmurs like aortic stenosis and HCM get softer."),
 ]),
 ("c12", "Quiz", [
  ("01", "Quick quiz. Pause after each one."),
  ("02", "One. A seventy-five year old with fainting on exertion and a harsh systolic murmur that spreads to the neck. Answer: aortic stenosis."),
  ("03", "Two. A young athlete collapses. The murmur gets louder when he stands up. Answer: hypertrophic cardiomyopathy."),
  ("04", "Three. A woman from a region with rheumatic fever has an opening snap and a diastolic rumble. Answer: mitral stenosis."),
  ("05", "Four. A healthy four year old with a musical murmur that softens on standing. Answer: a Still's murmur. Reassure."),
  ("06", "Five. A fixed split S2. Answer: an atrial septal defect."),
  ("07", "That's every murmur, explained properly. Save this video for exam day, and subscribe for a new deep dive every Friday."),
 ]),
]

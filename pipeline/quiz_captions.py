import quiz_eps as Q
CRED = {'pert': 'whooping cough, Dougjenkinson (CC BY-SA 4.0)', 'stridor': 'stridor in croup, James Heilman MD (CC BY-SA 3.0)',
        'crackles': 'crackles in pneumonia, James Heilman MD (CC BY-SA 3.0)', 'wheeze': 'wheeze, James Heilman MD; Natural Phi (CC BY-SA 3.0)',
        'afib': 'atrial fibrillation, James Heilman MD (CC BY-SA 3.0)', 'as': 'aortic stenosis, Kudriavtsev V, Polyshchuk V, Roy D (CC BY 2.0)',
        'still': "Still's murmur, Kudriavtsev V, Polyshchuk V, Roy D (CC BY 2.0)"}
TEACH = {
 53: "🫁 Whooping cough (pertussis)\n• Bordetella pertussis\n• Catarrhal stage → paroxysms of cough with an inspiratory \"whoop\" → post-tussive vomiting\n• Lymphocytosis on CBC\n💊 Treatment: azithromycin (also for close contacts); prevent with DTaP / Tdap (including in pregnancy)",
 54: "🫁 Stridor\n• High-pitched sound from a narrowed upper airway (larynx/trachea), often heard without a stethoscope\n• Croup (parainfluenza): barking cough, steeple sign\n• Epiglottitis: drooling, tripod position, thumbprint sign\n• Foreign body: sudden onset in a toddler\n💊 Treatment: secure the airway first; croup → dexamethasone ± nebulized epinephrine; epiglottitis → airway in the OR + IV ceftriaxone",
 55: "🫁 Crackles (rales)\n• Discontinuous pops, mostly on inspiration\n• Coarse: fluid (pneumonia, pulmonary edema, bronchiectasis)\n• Fine \"Velcro\": fibrosis (IPF, asbestosis)\n💊 Treatment: pneumonia → antibiotics; pulmonary edema → oxygen + IV furosemide; IPF → pirfenidone or nintedanib",
 56: "🫁 Wheeze\n• Continuous musical whistle, loudest on expiration\n• Narrowed small airways: asthma, COPD, anaphylaxis, bronchiolitis\n• Wheeze in one spot only → local blockage (tumor, foreign body)\n💊 Treatment: asthma attack → albuterol + ipratropium + steroids; anaphylaxis → IM epinephrine",
 57: "🫀 Atrial fibrillation\n• Irregularly irregular rhythm, no two beats alike\n• ECG: no P waves, fibrillatory baseline, irregular R-R\n• No atrial kick → no S4\n💊 Treatment: rate control (beta blocker or diltiazem); anticoagulate by CHA2DS2-VASc; unstable → synchronized cardioversion",
 58: "🫀 Aortic stenosis\n• Harsh crescendo-decrescendo systolic murmur, right upper sternal border → carotids\n• Elderly (calcific) or bicuspid valve (younger)\n• Syncope, angina, heart failure; pulsus parvus et tardus\n• Squatting louder, Valsalva softer\n💊 Treatment: severe or symptomatic → valve replacement (TAVR or surgical)",
 59: "🫀 Still's murmur (innocent)\n• Short, musical, vibratory systolic murmur at the left lower sternal border\n• Healthy child, ages 2–7; softer when standing\n• No symptoms, normal S2, no diastolic component\n💊 Treatment: reassurance; red flags (diastolic murmur, symptoms, loud ≥3/6) → echo",
}
CRED.update({'infant': 'newborn heartbeat, Huckelberry A. Finne (public domain)', 'brady': 'athletic bradycardia, Athletearrhythmia (CC0)',
 'sbo': 'small bowel obstruction, James Heilman MD (CC BY-SA 3.0)', 'bruit': 'carotid bruit, James Heilman MD (CC BY-SA 3.0)',
 'normal': 'normal heart sounds, James Heilman MD (CC0)', 'tachy': 'heartbeat at 150 bpm, ezwa (public domain)',
 'mvp': 'mitral valve prolapse, EmilyHopeS (CC BY-SA 4.0)'})
TEACH.update({
 60: "👶 Newborn heart rate\n• Normal newborn: 100–160 bpm (this one: 9 days old, ~130)\n• Adult at rest: 60–100 bpm\n• Newborn <100 bpm at birth → start ventilation (neonatal resuscitation)\n💊 Management: a healthy fast rate needs nothing; persistent >180–220 bpm in an infant → think SVT (vagal maneuvers, adenosine)",
 61: "🩻 Small bowel obstruction\n• High-pitched, tinkling bowel sounds early (silent later)\n• Colicky pain, distension, vomiting, no flatus\n• Most common cause: adhesions from prior surgery; then hernias\n• X-ray/CT: dilated loops with air-fluid levels\n💊 Management: NPO, NG tube decompression, IV fluids + electrolytes; surgery if strangulation (fever, constant pain, peritonitis)",
 62: "🫀 Athletic bradycardia\n• Resting HR <60 bpm in a trained heart (this one: ~42)\n• Bigger stroke volume + high vagal tone → fewer beats needed\n• Benign if no symptoms\n💊 Management: none if asymptomatic; bradycardia with dizziness/syncope → ECG, look for heart block, drugs, hypothyroidism; unstable → atropine, then pacing",
 63: "🫀 Normal heart sounds\n• S1 (\"lub\"): mitral + tricuspid valves closing, start of systole\n• S2 (\"dub\"): aortic + pulmonary valves closing, end of systole\n• No S3/S4, no murmur, regular rhythm\n💊 Management: none. Knowing normal is how you spot abnormal",
 64: "🩺 Carotid bruit\n• Whooshing sound over the carotid from turbulent flow through a narrowing (this one: ~70% stenosis)\n• Marker of atherosclerosis and stroke risk\n• Next step: carotid duplex ultrasound\n💊 Management: aspirin + high-intensity statin, BP/smoking control; symptomatic stenosis 70–99% → carotid endarterectomy (or stenting)",
 65: "🫀 Tachycardia\n• Resting HR >100 bpm (this one: ~150, regular)\n• Sinus causes: fever, pain, anxiety, dehydration, anemia, hyperthyroidism, PE\n• Regular narrow-complex ~150 → also think atrial flutter 2:1 or SVT\n💊 Management: treat the cause; stable SVT → vagal maneuvers, then adenosine; unstable (hypotension, chest pain) → synchronized cardioversion",
 66: "🫀 Mitral valve prolapse\n• Mid-systolic click ± late systolic murmur at the apex\n• Click moves earlier with standing/Valsalva, later with squatting\n• Most common in young women; linked to Marfan, Ehlers-Danlos\n💊 Management: usually reassurance; beta blocker for palpitations; severe mitral regurgitation → valve repair",
})
def caption(n, ig=True):
    e = Q.EPS[n]
    q = "Harmless or dangerous? 🔊 Sound on" if n in (59, 66) else f"Name That Sound #{e['n']} 🔊 Sound on. Can you name it in 3 seconds?"
    opts = '\n'.join(f"{'ABCD'[i]}) {o}" for i, o in enumerate(e['options']))
    ans = f"{'ABCD'[e['correct']]}) {e['options'][e['correct']]}"
    body = f"{q}\n\n{opts}\n\n👇 Comment your answer BEFORE the reveal\n\n.\n.\n.\n✅ Answer: {ans}\n\n{TEACH[n]}\n\n💾 Save it · 📩 Send it to your study buddy · Follow for {'more' if e.get('last') else '#' + str(e['n'] + 1)}\n\n🔊 Audio via Wikimedia Commons: {CRED[e['clip']]}"
    if not ig: body += "\nVoice is AI-generated."
    return body + "\n\n#USMLE #Step1 #SMLE #medstudent #nursingstudent #" + ("gastroenterology" if e['clip'] == 'sbo' else "cardiology" if e['clip'] in ('afib', 'as', 'still', 'infant', 'brady', 'normal', 'bruit', 'tachy', 'mvp') else "pulmonology")

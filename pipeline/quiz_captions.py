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
def caption(n, ig=True):
    e = Q.EPS[n]
    q = "Harmless or dangerous? 🔊 Sound on" if n == 59 else f"Name That Sound #{e['n']} 🔊 Sound on. Can you name it in 3 seconds?"
    opts = '\n'.join(f"{'ABCD'[i]}) {o}" for i, o in enumerate(e['options']))
    ans = f"{'ABCD'[e['correct']]}) {e['options'][e['correct']]}"
    body = f"{q}\n\n{opts}\n\n👇 Comment your answer BEFORE the reveal\n\n.\n.\n.\n✅ Answer: {ans}\n\n{TEACH[n]}\n\n💾 Save it · 📩 Send it to your study buddy · Follow for #{e['n'] + 1}\n\n🔊 Audio via Wikimedia Commons: {CRED[e['clip']]}"
    if not ig: body += "\nVoice is AI-generated."
    return body + "\n\n#USMLE #Step1 #SMLE #medstudent #nursingstudent #" + ("cardiology" if e['clip'] in ('afib', 'as', 'still') else "pulmonology")

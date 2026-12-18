# 06 — Key animation, breakdown și in-between

## Ordinea corectă
1. Layout approved.
2. Key poses: început, anticipare, extremă, impact, settle.
3. Breakdown: definește traseul dintre key poses.
4. In-betweens: completează mișcarea unde este necesar.
5. Cleanup și verificare de model.
6. Color/compositing.

## Reguli pentru AI
- Generează întâi key poses controlate, nu toate cadrele simultan.
- Folosește aceeași referință de personaj pentru fiecare poză.
- Controlează poza cu OpenPose/pose guide și păstrează camera fixă.
- Testează o singură tranziție între două key poses înainte de batch.
- Respinge cadrele cu schimbări de uniformă, proporții, anatomie sau scară.
- Interpolarea poate ajuta la mișcări line, dar nu repară un key pose greșit.

## Verificare de ciclu
Contact sheet + playback la viteza reală. Verifică: foot sliding, schimbarea înălțimii capului, greutatea bazinului, alternanța picioarelor, brațele opuse picioarelor, centura/catarama, pălăria și medaliile.

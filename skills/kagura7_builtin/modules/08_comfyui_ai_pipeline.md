# 08 — Pipeline AI / ComfyUI

## Pentru KAGURA-7
- Folosește model sheet-ul aprobat ca referință de identitate.
- Folosește OpenPose sau alt control de poziție pentru gest și schelet.
- Ține camera, rezoluția, seed strategy și promptul de bază stabile pe shot.
- Păstrează un prompt negativ pentru deformări, membre suplimentare, schimbări de costum și text accidental.
- Salvează fiecare output cu shot/frame ID, seed, prompt și workflow version.

## Batch sigur
1. Verifică serviciul ComfyUI.
2. Verifică fișierele de intrare și nodurile necesare.
3. Rulează un singur frame de test.
4. Verifică rezultatul vizual și logul.
5. Abia apoi rulează batch-ul.
6. Așteaptă confirmarea fiecărui job și verifică fișierul rezultat.
7. Construiește contact sheet și preview.
8. Nu suprascrie referințele originale.

## Limite importante
- Un control pose nu garantează identitatea personajului.
- Un model patch/control model poate să nu fie compatibil cu orice checkpoint sau workflow GGUF.
- Nu presupune că nodurile există: verifică /object_info.
- Dacă modelul depășește VRAM-ul, testează la rezoluție mai mică sau cu setări low-VRAM; nu promite performanță înainte de test.
- Optical flow poate produce artefacte; inspectează fiecare tranziție.

# ASTRA Studio V4.6 – KAGURA-7

- Pornită din arhiva V4.5 disponibilă.
- Character & Villain Manager citește distribuția din registrul JSON prin endpoint-ul `/api/cast`.
- Lord Varkon este antagonistul comic major recurent: teatral, grandilocvent, vanitos și convins că orice înfrângere este o retragere temporară.
- Yorgan este companionul său recurent: gigant politicos, blând, practic și loial, cu umor bazat pe contrastul cu teatralitatea lui Varkon.
- Regulile de producție transmit canonul Varkon/Yorgan agenților AI.
- Eliminată o referință JavaScript către un element UI inexistent din V4.5.
- Progresul rămâne calculat din evenimentele reale ale agenților; nu este progres animat fictiv.

## Pornire
Rulează `Porneste_ASTRA_KAGURA7.bat`. Interfața este la `http://127.0.0.1:8765`.
Skill-urile externe sunt scanate din `E:\skill ai`; modelul implicit este `qwen3.5:4b`; ComfyUI este verificat la `127.0.0.1:8188`.

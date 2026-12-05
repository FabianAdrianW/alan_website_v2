# alan_website_v2

Druga strona portfolio Alana: statyczny model 3D aparatu (Three.js, proceduralny) → kliknięcie → wejście w ekran → galeria sterowana panelem aparatu (lupa, INFO, Q, pokrętło + SET, ▶).

## Zdjęcia
Strona czyta `photos/meta.json` oraz `photos/<plik>.jpg` i miniatury `photos/t/<plik>.jpg`.
Bez zdjęć pokazuje ciemne kadry zastępcze.

```
python3 tools/prepare_photos.py alan_instagram.zip
```

## Sterowanie
- klik / Enter — wejście w ekran
- pokrętło (przeciąganie, kółko, strzałki) — kolejne zdjęcie
- SET / Enter — indeks ↔ zdjęcie · INFO / I · Q / Q · lupa / Z · ▶ / P
- ESC — cofnij / wyjdź z aparatu

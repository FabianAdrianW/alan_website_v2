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

## Case study (przycisk INFO w galerii)
Opisy projektów są w `photos/cases.json`, kluczem jest numer kadru (`001`–`179`):
```json
"015": {"tytul": "Nazwa projektu", "opis": "Co było robione…", "data": "11.2025", "miejsce": "Wrocław",
        "rola": "Zdjęcia, światło", "ekipa": "Modelka: …, MUA: …", "link": "https://…"}
```
Puste pola się nie wyświetlają. Bez wpisu INFO pokazuje numer, datę/miejsce z Instagrama i format.

## Projekty
`photos/projects.json` — lista projektów (kolejność = kolejność na stronie i w aparacie):
```json
{"id":"tajlandia","nazwa":"Tajlandia","rok":"2024","kadry":["049","056"],"okladka":"049","opis":"Krótki opis projektu"}
```
Podział jest roboczy (po sesjach, osobach i miejscach z Instagrama) — popraw nazwy, składy i dopisz `opis`.
W aparacie: SET → zakładka „Projekty” albo Q → „Projekty”. Pokrętło przewija wtedy tylko kadry projektu.

## Szybkość
Po dodaniu lub podmianie zdjęć uruchom `python tools/optimize.py` — tworzy lekkie wersje WebP (640/1080/1600 px) w `photos/w/` i mikropodglądy w `meta.json`. Strona korzysta tylko z nich; oryginalne JPEG-i zostają jako źródło.

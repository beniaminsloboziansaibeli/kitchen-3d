# Bucătărie 3D — proiect de bucătărie în L

**Model 3D interactiv:** https://beniaminsloboziansaibeli.github.io/bucatarie-3d/bucatarie.html
**Fișa proiectului:** https://beniaminsloboziansaibeli.github.io/bucatarie-3d/proiect-pdf.html

Am proiectat o bucătărie reală în L de la zero, cu modelul 3D scris în cod. Toate dimensiunile sunt în milimetri, la fel ca în proiectul pentru atelierul de mobilă.

## Ce conține
- **`bucatarie.html`**: modelul 3D în **three.js**, pe care îl poți roti cu mouse-ul (OrbitControls). Are corpurile, fațadele, blatul, chiuveta și instalațiile, iar variantele de culori se schimbă din pagină. Scena se exportă în `scena.json`.
- **`blender/randare.py`**: script **Python pentru Blender** care reconstruiește scena din `scena.json` și o randează realist (Cycles), din mai multe unghiuri, fără nicio intervenție manuală:
  ```bash
  blender -b -P blender/randare.py -- all 128 1920 1200 randari
  ```
- **`proiect-pdf.html`** și `Bucatarie-proiect.pdf`: fișa pentru atelier, cu vederi din față, din lateral și de sus, schemele de instalații pe pereți și variantele de culori.
- `randari/` și `chiuveta/`: randările finale și detaliile tehnice ale zonei de chiuvetă.

**Stack:** three.js · JavaScript (ES modules) · Python · Blender (Cycles) · HTML/CSS pentru print

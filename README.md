# Kitchen 3D — an L-shaped kitchen designed in code

**Interactive 3D model:** https://beniaminsloboziansaibeli.github.io/kitchen-3d/bucatarie.html
**Spec sheet:** https://beniaminsloboziansaibeli.github.io/kitchen-3d/proiect-pdf.html

| Interactive three.js model | Blender (Cycles) render from the same scene |
|---|---|
| ![three.js view of the L-shaped kitchen in the white and natural-oak variant, with camera presets, colour variants and layer toggles at the top](docs/screenshots/threejs-viewer.webp) | ![Photorealistic Blender render of the L-shaped kitchen with pastel pink base cabinets, gold handles, built-in oven column and fridge](docs/screenshots/blender-render.webp) |

I designed a real L-shaped kitchen from scratch, with the 3D model written in code. All dimensions are in millimetres, exactly as in the plan sent to the furniture workshop.

## What's inside
- **`bucatarie.html`**: the 3D model in **three.js**, which you can rotate with the mouse (OrbitControls). It has the cabinets, fronts, worktop, sink and plumbing, and colour variants can be switched on the page. The scene exports to `scena.json`.
- **`blender/randare.py`**: a **Python script for Blender** that rebuilds the scene from `scena.json` and renders it photorealistically (Cycles) from several angles, with no manual work:
  ```bash
  blender -b -P blender/randare.py -- all 128 1920 1200 randari
  ```
- **`proiect-pdf.html`** and `Bucatarie-proiect.pdf`: the workshop spec sheet, with front, side and top views, wall plumbing diagrams and colour variants.
- `randari/` and `chiuveta/`: final renders and technical details of the sink area.

The labels inside the model and spec sheet are in Romanian.

**Stack:** three.js · JavaScript (ES modules) · Python · Blender (Cycles) · HTML/CSS for print

## License

Code: MIT, see [LICENSE](LICENSE).

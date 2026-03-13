# Crayons

A responsive web photo editor that runs entirely in the browser. All image operations from **marilyn.py**, **marilyn_v2.py**, and **marilyn_v3.py** are implemented in JavaScript — no server required.

**Repo:** [github.com/christopherAlberts/Crayons](https://github.com/christopherAlberts/Crayons)

## Features (same as Marilyn, in the browser)

- **Transform:** Mirror (horizontal, 1 flip), flip vertical, rotate left/right
- **Slice & shuffle:** Split image into columns and reorder (left, right, left+1, right−1, …)
- **Palette:** K-means color extraction and palette bar (top, bottom, left, right)
- **Border & text:** Expand with border color and optional caption in the bottom border
- **Pixelate:** Block pixelation using dominant color per block

## Run the app

Open **index.html** in a modern browser (Chrome, Firefox, Safari, Edge). You can double-click the file or open it via any static file server. No Python or backend needed.

## Project layout

```
├── index.html       # Web UI
├── css/
│   └── style.css    # Orange theme, responsive
├── js/
│   ├── effects.js   # Marilyn operations in JavaScript
│   └── app.js       # Upload, UI, apply effects
├── marilyn_v3.py    # Original Python reference
├── marilyn_v2.py
├── marilyn.py
└── README.md
```

Optional: **server.py** and **requirements.txt** are for running a Flask server if you prefer; the app works without them.

## Connect to the GitHub repo

```bash
git init
git remote add origin https://github.com/christopherAlberts/Crayons.git
git add .
git commit -m "Crayons web app (Marilyn operations in JS)"
git branch -M main
git push -u origin main
```

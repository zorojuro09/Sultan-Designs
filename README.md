# Sultan Designs

Portfolio website for **Sultan Aleje**, UI/UX designer. A static site built with plain HTML, CSS and JavaScript (no framework, no npm install).

## Run it locally

Open `index.html` in a browser, or serve the folder:

```bash
python -m http.server 8000
# then visit http://localhost:8000
```

## Project structure

```
.
├── index.html              # Home
├── projects.html           # Work (with All / Mobile / Web / Live filters; also the shell for case-study pages)
├── about.html              # About
├── mobile-apps.html        # Redirects to projects.html?filter=mobile (old links keep working)
├── web-designs.html        # Redirects to projects.html?filter=web
├── live-projects.html      # Redirects to projects.html?filter=live
├── case-studies/           # Generated case-study pages (do not edit by hand)
├── case-study-content/     # Editable JSON content for each case study
├── scripts/                # Python build script for the case studies
├── css/
│   ├── site.css            # Design system and shared components (all pages)
│   ├── about.css           # About page
│   ├── process.css         # About page "How I design" diagrams
│   ├── case-study.css      # Case-study pages
│   └── nexa-study.css      # Extra styles for the NEXA case study
├── js/
│   ├── site.js             # Motion and interactions (menu, page transitions, cursor, reveals, filters)
│   ├── vendor/             # GSAP (+ ScrollTrigger, SplitText, CustomEase) and Lenis, served locally
│   ├── design-process.js   # About page "How I design" section
│   ├── case-study-outline.js
│   └── nexa-study.js
├── assets/
│   ├── icons/
│   └── images/
│       └── case-studies/<project>/   # Drop high-res case-study exports here
└── CASE_STUDY_MEDIA.md     # List of media each case study expects
```

## Design system

The look takes its cues from studionamma.com: a flat grey canvas, huge condensed uppercase headings, small letter-spaced mono labels and a blue cursor dot.

- **Type:** Archivo at 62% width, weight 800 for display (`.h1`–`.h4`), Archivo for body text and IBM Plex Mono for labels (`.mono`), from Google Fonts. The "Sultan" wordmark (nav and footer, `.script`) uses Priestacy, a licensed font: put `Priestacy.woff2` (or `.otf` / `.ttf`) in `assets/fonts/` and it is picked up. Until then the free Mrs Saint Delafield stands in.
- **Colour:** dark only. `#111` background, `#e4e4e4` ink, `#1c1c1c` surfaces, `#0000ff` cursor accent.
- **Motion hooks** (handled by `js/site.js`): `data-split` (letters rise in), `data-lines` (lines rise in), `data-mono` (mono label slides up), `data-fade`, `.visual__curtain` (image reveal), `.grow-in` (pop in), `data-roll` (hover text roll), `data-cursor="Label"` (cursor label), `data-preview="image"` (image follows the pointer). Everything stays readable with reduced motion or without JavaScript.

## Editing case studies

The pages in `case-studies/` are generated. To change one:

1. Edit its JSON file in `case-study-content/`.
2. Add any media exports to `assets/images/case-studies/<project>/` (see `CASE_STUDY_MEDIA.md` for file names).
3. Rebuild (Python 3.9+):

   ```bash
   python scripts/build-case-studies.py
   ```

Missing media show as placeholders until the files are added.

## Deploying

The site works as-is on GitHub Pages: in the repository settings, enable Pages from the `main` branch, root folder.

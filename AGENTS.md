# AGENTS.md

## Cursor Cloud specific instructions

### Project overview

Static presentation website for whale diving behavior analysis (Applied ML course). No backend, no database, no build step. The site is vanilla HTML/CSS/JS served from `index.html`.

### Running the dev server

```
python3 -m http.server 8080 --directory /workspace
```

Then open `http://localhost:8080/` in Chrome. A simple HTTP server is needed (rather than `file://`) because the site loads iframes for interactive visualizations.

### npm dependencies

`npm install` installs packages used only by the `export_slides.js` utility (puppeteer, sharp, pptxgenjs, svg2img). These are not required to view or develop the site, but are part of the project tooling.

### Lint / Test / Build

- **Lint**: No ESLint or other linter is configured. The project has no lint command.
- **Tests**: No automated test framework is configured.
- **Build**: No build step. The site is served as raw static files.

### R visualization scripts

The `Visualization_Poster_Appendix/` directory contains R scripts for generating poster visualizations. Pre-generated outputs already exist. Running these scripts requires R with packages like `ggplot2`, `dplyr`, `rhdf5`, etc. This is optional and not needed for the main site.

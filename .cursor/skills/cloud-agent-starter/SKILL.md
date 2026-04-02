---
name: cloud-agent-starter
description: Quick start for Cloud agents in this repository. Covers how to start the static presentation, test the browser flows, work with the Node export dependencies, run the R visualization appendix, and record new runbook knowledge.
---

# Cloud agent starter

Use this skill when you need to run, test, or debug this repository and want the shortest path to a useful local workflow.

## Repo map

- Root presentation app: `index.html`, `css/`, `js/`, `presentation/`, `visualizations/`
- Node tooling only: `package.json`, `export_slides.js`
- R visualization appendix: `Visualization_Poster_Appendix/`

## First five minutes

1. Start in `/workspace`.
2. Check the basic runtimes you need for the task:
   - `node -v`
   - `npm -v`
   - `python3 --version`
   - `Rscript --version`
3. Read the task and pick the smallest matching area below.
4. Do not assume there is login, auth, seeded accounts, feature flags, or an `.env` file. None are documented in this repo.

## Codebase area: static presentation shell

Use this area for changes in `index.html`, `css/`, `js/main.js`, `presentation/`, or `visualizations/`.

### Setup

- Prefer serving the site over HTTP even though `README.md` says local file access is enough.
- Reason: `presentation/presentation_helper.js` loads markdown with `fetch(...)`, which is more reliable over `http://127.0.0.1` than `file://`.

### Start the app

From `/workspace`:

`python3 -m http.server 8000`

Then open:

`http://127.0.0.1:8000/index.html`

### Practical test workflow

Run these checks after UI changes:

1. Home page loads and the navbar renders.
2. Markdown-backed sections render real content, not an inline error like `Failed to load content`.
3. At least one modal slide opens and closes.
4. The hierarchical visualization iframe loads from `visualizations/hierarchical_dive_visualization.html`.
5. If you changed mobile behavior, use responsive mode and re-test the hamburger menu.

### Known blockers in this repo

- `README.md` mentions `reorganize.sh`, but that script is not checked in.
- `README.md` mentions a `dashboard/` directory, but it is not checked in.
- The dive-frame assets are present, but the dimensionality reduction section references `assets/dimensionality_reduction/sequence_visualization_1.png`, which returns `404` in this workspace. Expect that image slot to stay broken until the file is added or the path is changed.

## Codebase area: markdown-backed presentation content

Use this area for files in `presentation/`.

### How it works

- `presentation/presentation_helper.js` fetches markdown files and converts them to HTML in the browser.
- A direct file open can hide path issues, browser security issues, or both. Re-test through the local HTTP server.

### Concrete test workflow

1. Start the root HTTP server on port `8000`.
2. Open `index.html`.
3. Go to the section that renders the markdown file you changed.
4. Refresh the page.
5. Confirm the content appears as formatted HTML.
6. If the page shows `Failed to load content`, inspect the markdown file path first.

## Codebase area: Node export and automation tooling

Use this area when the task mentions `export_slides.js`, Puppeteer, slide export, image conversion, or adding a repeatable automation script.

### What exists today

- `package.json` declares dependencies only.
- There is no checked-in `npm start`, `npm test`, or export CLI script.
- `export_slides.js` attaches `exportSlides()` to `window`, so the current export flow is browser-driven.

### Setup

From `/workspace`:

- `npm ci` if `node_modules/` is missing or stale
- `npm install` if you intentionally need to refresh the lockfile

### Fast smoke test

Use a one-line Node check to confirm the declared libraries load:

`node -e "require('puppeteer'); require('pptxgenjs'); require('sharp'); require('svg2img'); console.log('node deps ok')"`

### Practical test workflow

For browser-side export work:

1. Start the root HTTP server.
2. Open `index.html` in a browser.
3. Open DevTools console.
4. Run `exportSlides()`.
5. Confirm the browser downloads the expected slide HTML files.

For repeatable automation:

1. Add a task-specific script under the repo root.
2. Run it with `node your_script.js`.
3. Document the new script in this skill once it proves reliable.

## Codebase area: R visualization appendix

Use this area for `Visualization_Poster_Appendix/`.

### Files that matter first

- `Visualization_Poster_Appendix/scripts/run_all.R`
- `Visualization_Poster_Appendix/scripts/01_setup.R`
- `Visualization_Poster_Appendix/scripts/02_data_loading.R`
- `Visualization_Poster_Appendix/scripts/03_composite_dashboard.R`
- `Visualization_Poster_Appendix/scripts/04_dive_overview.R`
- `Visualization_Poster_Appendix/scripts/05_dive_frames.R`
- `Visualization_Poster_Appendix/scripts/06_hierarchical_visualization.R`
- `Visualization_Poster_Appendix/scripts/07_energetics_analysis.R`
- `Visualization_Poster_Appendix/scripts/data_config.yaml`

### Setup

- `Rscript` must be installed and on `PATH`.
- `01_setup.R` auto-installs required R packages from CRAN and Bioconductor.
- Full pipeline runs require `Visualization_Poster_Appendix/data/dive_analysis.h5`.
- This workspace includes `Visualization_Poster_Appendix/data/dive_analysis.h5`, so full pipeline testing is data-ready once `Rscript` is available.

### Full pipeline

From `/workspace/Visualization_Poster_Appendix/scripts`:

`Rscript run_all.R`

Expected result:

- outputs in `../output/`
- a browser-openable HTML file at `../output/04_hierarchical_visualization.html`

### Concrete testing workflows by appendix area

#### CSV-only smoke test

Use this when you need a quick data load check and do not need HDF5:

`Rscript -e "source('02_data_loading.R'); x <- load_csv_data('../data/mn09_203a.csv','../data/log_mn09_203a.csv'); cat(nrow(x$data), nrow(x$log), '\n')"`

#### Composite dashboard only

Use this when changing `03_composite_dashboard.R` or shared plotting helpers:

`Rscript -e "source('01_setup.R'); source('02_data_loading.R'); source('03_composite_dashboard.R'); x <- load_csv_data('../data/mn09_203a.csv','../data/log_mn09_203a.csv'); create_composite_dashboard(x, '../output/01_composite_dashboard_smoke.png')"`

#### HDF5-backed visualizations

Use these only when `../data/dive_analysis.h5` exists and `Rscript` is available:

- `04_dive_overview.R`
- `05_dive_frames.R`
- `06_hierarchical_visualization.R`
- `07_energetics_analysis.R`
- full `run_all.R`

If `Rscript` is missing, say that full validation is blocked by the base image. If `dive_analysis.h5` is missing in a different workspace snapshot, say that full validation is blocked by missing data. Do not claim the pipeline was fully tested unless both runtime and data are present.

### Known blockers in this repo

- `Rscript` may be missing from the base image.
- Package installation needs network access.
- `Visualization_Poster_Appendix/README.md` mentions a `docs/` directory, but that directory is not checked in here.
- The appendix README states that synthetic fallback data has been removed. Treat missing real data as a hard block for full pipeline tests.

## Login, feature flags, mocks, and external workflow steps

There is no in-repo evidence of:

- login or auth flows
- test accounts
- seeded users
- feature flags
- mock service setup
- `.env` or `.env.example`

Cloud agent rule for this repo:

1. Do not invent credentials, flags, or setup steps.
2. If a task depends on an external service, ask for that service's runbook or test account.
3. If the task is still partly testable without that dependency, test the local part and clearly name the blocker.

## How to update this skill

Whenever you discover a new reliable startup step, test trick, or runbook fix:

1. Add the exact command.
2. Add the required working directory.
3. Add the prerequisite or missing dependency, if any.
4. Add the success signal the next agent should look for.
5. Add the failure mode if it is common and easy to recognize.
6. Remove or rewrite stale steps when files or scripts disappear.

Keep this file concrete. Prefer repo-specific commands and failure modes over generic advice.

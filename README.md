# VIB updates

The current baseline is Pankaj Rana’s website and PDF report, selected on 8 December 2026.

- Website source: https://github.com/pankajrana25/VIB-updated at `61cf948edec25853c8b27d09dc8ee93a9c795daa`. Its `dist/` files are copied into `dist/` here.
- PDF report source: https://github.com/pankajrana25/VIB-PDF-Report at `a0831cae30e09b252dc239d755a5ba0a35ea9c44`. Its `v3/` files are copied into `dist/pdf-report/` here.

## Preview and deployment

Run `python3 -m http.server 4336 --directory dist` and open http://localhost:4336/ for the website or http://localhost:4336/pdf-report/ for the report. The report repository also includes `web-preview.html` and existing downloadable artifacts in that folder.

Production website: https://vib-updates.vercel.app/ . Report preview: https://vib-updates.vercel.app/pdf-report/ .

The user’s existing Vercel project `vib-updates` is connected to this GitHub repository and publishes checked-in `dist/` from `main` without a build step. Pushes to the staging branches create preview deployments. Pankaj’s Vercel project is separate from this publishing setup.

## Collaboration

Use `main` as the shared baseline, `ishaan-staging` for Ishaan, `pankaj-staging` for Pankaj, and `vikas-staging` for Vikas. These branch names already exist. Rebase new changes on main before merging.

Update source-provenance.json with each canonical import. Keep changes scoped to this selected baseline; the older prototypes are historical.

## History and verification

Earlier shared website versions remain in Git history and the V5/V6 tags. Full clones, final source archives, SHA-256 manifests and a pre-migration Git bundle are stored in the local VIB updates workspace. All earlier project prototypes, designs, QA, research and the old checkout are archived locally under `VIB updates/archive/2026-12-08/previous-project-work/`; archived work is historical. No current backend, score-model or production-readiness claim is implied by importing these files.

The import was checked for byte equality across all canonical published files. HTML resource references are checked separately from browser and print behaviors.

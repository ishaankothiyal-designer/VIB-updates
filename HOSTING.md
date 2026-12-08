# VIB publishing

Accepted 8 December 2026: use Pankaj Rana’s website and PDF report as the active code, archive all earlier project work, and host through the user’s existing GitHub and Vercel setup.

- GitHub: https://github.com/ishaankothiyal-designer/VIB-updates
- Production branch: `main`
- Vercel project: `vib-updates`, in `design-ea38`
- Production website: https://vib-updates.vercel.app/
- Report preview: https://vib-updates.vercel.app/pdf-report/
- Output directory: `dist`, no build or install step
- Collaborator branches: `ishaan-staging`, `pankaj-staging`, `vikas-staging`

Changes live in GitHub. Push staging work to review a Vercel preview, then merge approved changes into main to update production. The existing Vercel project owns the production address; Pankaj’s personal Vercel project is not required.

Canonical import commits and folder mapping are in `source-provenance.json`. Original source snapshots remain in the local workspace. Do not edit historical copies as active source.

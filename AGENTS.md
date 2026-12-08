# VIB updates

Use Cars24 for brand naming in new or edited authored text; preserve functional identifiers and exact source references.

The selected sources and pinned commits are recorded in `source-provenance.json`. Website authored assets live in `dist/`; report authored assets live in `dist/pdf-report/`. These are static, checked-in deployment files. Preserve canonical imported bytes unless a requested change requires editing them.

Preview: `python3 -m http.server 4336 --directory dist`. Verify affected resource links and inspect changed behavior in the browser. PDF print behavior needs separate validation from web preview behavior. Do not infer live service or score-model behavior from these frontend artifacts.

Keep provenance current when importing source changes. Earlier experiments remain in Git history. Publishing and branch operations require authorization in the current task.

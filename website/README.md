# Website

Static site for the paired-cohort study of team size and the Disruption Index. `npm ci`, then `npm run build` writes `dist/` (index.html, 404.html, data.json). `npm run check` compares the shipped data back to claims.json and results/. `python3 tools/check_export.py <file>` checks a saved comparison. Set `SITE_BASE` to the path the host serves the site under.

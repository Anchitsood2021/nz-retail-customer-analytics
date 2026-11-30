# GitHub publishing guide

Suggested repository: **nz-retail-customer-analytics**. Description: **Reproducible NZ retail portfolio: seeded transactions, Stats NZ benchmarks, reconciled T-SQL/DuckDB, RFM and a Power BI project.**

Topics: python, sql-server, tsql, duckdb, power-bi, dax, retail-analytics, new-zealand, data-quality, portfolio. Pin this repository on your profile after reviewing it. The publication copy targets the public repository linked in README; release and remote verification are recorded separately.

## Exact local commands (PowerShell)

Run from the extracted project folder. Git must be installed. The first command starts a repository only if one does not already exist.

```powershell
git init
git branch -M main
git add .
git status --short
git diff --cached --stat
git commit -m "feat: build reproducible NZ retail analytics portfolio"
```

Check the staged listing: data/raw, .env, .venv, logs, .pbi and local settings must be absent. The publication copy includes processed CSVs for convenient review. Benchmark/sample inputs, PBIP source, reports, study files and documentation should be present. The ZIP includes convenient generated data for local review, including raw inputs and the local database, which remain ignored in Git.

Create an empty public repository named nz-retail-customer-analytics in GitHub with no generated README, licence or gitignore (those are supplied). Copy its HTTPS URL. The following commands prompt for your actual URL without a fake account name:

```powershell
$PortfolioRemote = Read-Host "Paste the HTTPS repository URL from GitHub"
git remote add origin $PortfolioRemote
git push -u origin main
```

For an existing origin, inspect it using `git remote -v`; use `git remote set-url origin $PortfolioRemote` only when intentionally changing it. Authenticate through Git's normal credential flow. Never put tokens in scripts or the URL.

## Review and presentation

Open Actions and inspect the first CI run; a workflow file alone is not a green check. README badges intentionally do not claim hosted CI success. Use concise commits such as feat:, fix:, docs: and test:, stating the behaviour changed. Small semantic changes to model.bim/PBIR are reviewable; generated .pbi caches stay ignored.

After completing the native Power BI checklist, export genuine screenshots to reports/screenshots/executive.png and regions.png. Remove personal/account information, use 100% readable zoom and include selected filters. Update README image links and commit with `git add README.md reports/screenshots`, then `git commit -m "docs: add verified Power BI screenshots"` and `git push`. Current figures are labelled Python data previews, not native Power BI screenshots.

For Auckland recruiters, lead with the business question, a real reconciliation number, the architecture and a 2-minute explanation. Link the verification report and known limits. Do not describe synthetic revenue as employer revenue or promise realised cost savings. Include a short demonstration recording only after you can explain each measure.

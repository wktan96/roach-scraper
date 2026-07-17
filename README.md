# ROACH (RoHS & REACH) Data Scraper

Automated Selenium tool that reads MPNs from **Sheet1** of a BOM workbook,
looks each one up on **SiliconExpert**, extracts RoHS and REACH compliance
status, and writes colour-coded results back into the same sheet.

---

## Quick Start

```bash
# 1. Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Sync dependencies
uv sync

# 3. Run (visible browser — recommended for first run)
uv run app/collector.py --input RoHs_REACH_Data_Collection.xlsx

# 4. Run headless (CI / server)
uv run app/collector.py --input RoHs_REACH_Data_Collection.xlsx --headless
```

Credentials are read from `.env` automatically:

```
SE_EMAIL=your@email.com
SE_PASS=yourpassword
```

---

## How It Works

```
Sheet1 (col D = MPN)
        │
        ▼
  collector.py          ← orchestration only
        │
        ├─► auth.py     ← login to SiliconExpert
        ├─► scraper.py  ← search → result → compliance tab → extract
        ├─► excel.py    ← read Sheet1 / write results
        └─► checkpoint.py ← resume support
```

Results are written back to **Sheet1** with colour-coded RoHS and REACH cells:

| Colour | Meaning      |
|--------|--------------|
| Green  | Yes          |
| Red    | No           |
| Yellow | Exempt       |
| Grey   | Not Found    |

---

## Project Structure

```
rohs_reach_collector/
├── collector.py      ← entry point (orchestration)
├── auth.py           ← SiliconExpert login
├── scraper.py        ← part lookup & compliance extraction
├── excel.py          ← Sheet1 read / write
├── checkpoint.py     ← resume support
├── schemas.py        ← data models (BomPart, ComplianceResult)
├── constants.py      ← all constants
├── logger.py         ← logging setup
├── pyproject.toml    ← uv project config & dependencies
├── .env              ← credentials (never commit)
├── collector.log     ← generated at runtime
└── checkpoint.txt    ← generated at runtime (auto-deleted on success)
```

---

## CLI Options

| Flag         | Default | Description                                                  |
|--------------|---------|--------------------------------------------------------------|
| `--input`    | —       | Path to the .xlsx BOM file (**required**)                    |
| `--email`    | .env    | SiliconExpert e-mail (overrides `SE_EMAIL`)                  |
| `--password` | .env    | SiliconExpert password (overrides `SE_PASS`)                 |
| `--headless` | off     | Run Chrome without a visible window                          |
| `--delay`    | 2.0     | Base pause (s) between page actions — raise if rate-limited  |

---

## Resume Support

If the run is interrupted (Ctrl-C, crash, network drop), a `checkpoint.txt`
tracks completed MPNs. Re-running the same command skips already-processed
parts and continues from where it left off. The checkpoint is auto-deleted
after a clean finish.

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| Login fails | Check `.env` credentials; run without `--headless` to observe the login page |
| `RoHS = Not Found` for many parts | SiliconExpert may have changed its layout; inspect the compliance section manually without headless |
| Rate-limited / CAPTCHA | Increase `--delay 4.0` and run during off-peak hours |
| `chromedriver` version mismatch | `uv sync` then retry — `webdriver-manager` auto-downloads the correct driver |
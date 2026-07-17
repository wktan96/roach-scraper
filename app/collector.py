"""
RoHS & REACH Data Collector — entry point
==========================================
Orchestrates login → lookup → write for every MPN in Sheet1.

Usage
-----
  uv run collector.py --input RoHs_REACH_Data_Collection.xlsx [--headless] [--delay 2.0]

Environment
-----------
  SE_EMAIL   SiliconExpert login e-mail  (or set in .env)
  SE_PASS    SiliconExpert password      (or set in .env)
"""

import argparse
import os
from pathlib import Path

from dotenv import load_dotenv

import checkpoint
from auth import login, logout, AuthenticationError
from constants import SAVE_INTERVAL
from driver import build_driver
from excel import *
from logger import log
from schemas import ComplianceResult
from scraper import lookup_part
import time


def run(args: argparse.Namespace) -> None:
    load_dotenv()
    email    = os.getenv("SE_EMAIL") or args.email
    password = os.getenv("SE_PASS")  or args.password

    if not email or not password:
        raise SystemExit("❌  Credentials missing. Set SE_EMAIL / SE_PASS in .env or pass --email / --password.")

    xlsx_path = Path(args.input)
    if not xlsx_path.exists():
        raise SystemExit(f"❌  File not found: {xlsx_path}")

    parts     = read_data(xlsx_path)
    done_mpns = checkpoint.load()
    remaining = [p for p in parts if p.mpn not in done_mpns]

    log.info(f"Parts total={len(parts)}  remaining={len(remaining)}  already_done={len(done_mpns)}")

    results: list[ComplianceResult] = [
        ComplianceResult(mpn=mpn, rohs="(resumed)", reach="(resumed)")
        for mpn in done_mpns
    ]

    driver = build_driver(headless=args.headless)

    try:
        login(driver, email, password)

        for i, part in enumerate(remaining, start=1):
            log.info(f"[{i}/{len(remaining)}] Looking up: {part.mpn}")
            res = lookup_part(driver, part.mpn, delay=args.delay)
            results.append(res)
            checkpoint.save(part.mpn)

            if i % SAVE_INTERVAL == 0:
                write_data(xlsx_path, results, parts)
                log.info(f"  ↳ Intermediate save at part #{i}")

    except AuthenticationError:
        log.critical("Pipeline aborted due to authentication failure. See log for details.")
        raise SystemExit(1)
    
    except KeyboardInterrupt:
        log.warning("Interrupted by user — saving progress …")

    except Exception as e:
        # Catch-all for unexpected scraping/driver crashes *outside* of login
        log.exception(f"Unexpected pipeline crash: {e}")
        
    finally:
        # logout(driver)
        # time.sleep(10)
        driver.quit()

    write_data(xlsx_path, results, parts)

    found  = sum(1 for r in results if r.rohs not in ("Not Found", "(resumed)"))
    errors = sum(1 for r in results if r.error)
    log.info("=" * 60)
    log.info(f"Done.  Total={len(results)}  Found={found}  Errors={errors}")

    checkpoint.clear()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Automated RoHS / REACH collector via SiliconExpert")
    p.add_argument("--input",    required=True, help="Path to the BOM .xlsx file")
    p.add_argument("--email",    default=None,  help="SiliconExpert e-mail (or SE_EMAIL env var)")
    p.add_argument("--password", default=None,  help="SiliconExpert password (or SE_PASS env var)")
    p.add_argument("--headless", action="store_true", default=False,
                   help="Run Chrome without a visible window")
    p.add_argument("--delay",    type=float, default=2.0,
                   help="Base pause in seconds between page actions (default: 2.0)")
    return p.parse_args()


if __name__ == "__main__":
    run(parse_args())
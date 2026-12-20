import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "evals" / "results"


def get_url():
    url = os.environ.get("N8N_WEBHOOK_URL", "").strip()
    if url:
        return url
    secrets = ROOT / ".streamlit" / "secrets.toml"
    if secrets.is_file():
        for line in secrets.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("N8N_WEBHOOK_URL"):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def main():
    url = get_url()
    if not url:
        print("N8N_WEBHOOK_URL not found.")
        sys.exit(1)

    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    df = pd.read_csv(RESULTS / "predictions_B.csv").fillna("")
    sample = df.head(limit)

    for _, row in sample.iterrows():
        payload = {
            "filename": str(row["filename"]),
            "label": str(row["label"]),
            "predicted_status": str(row["predicted_status"]),
            "confidence": row["confidence"] if row["confidence"] != "" else None,
            "reason": str(row["reason"]),
        }
        r = requests.post(url, json=payload, timeout=30)
        print(r.status_code, payload["filename"], payload["predicted_status"])
        time.sleep(1)


if __name__ == "__main__":
    main()

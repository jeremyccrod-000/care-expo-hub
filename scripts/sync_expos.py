import csv
import io
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_PATH = Path("data.json")
TZ_TW = ZoneInfo("Asia/Taipei")


def normalize_row(row: dict, now_str: str) -> dict | None:
    title = str(row.get("title", "")).strip()
    date = str(row.get("date", "")).strip()[:10]
    if not title or len(date) != 10:
        return None
    return {
        "title": title,
        "category": str(row.get("category", "長照")).strip() or "長照",
        "region": str(row.get("region", "國內")).strip() or "國內",
        "date": date,
        "location": str(row.get("location", "")).strip(),
        "source": str(row.get("source", "官方公告")).strip() or "官方公告",
        "url": str(row.get("url", "#")).strip() or "#",
        "updatedAt": str(row.get("updatedAt") or now_str).strip(),
    }


def fetch_remote_rows(url: str, now_str: str) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": "CareExpoHub-Sync/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8-sig")

    text = raw.lstrip()
    if text.startswith("[") or text.startswith("{"):
        payload = json.loads(text)
        items = payload.get("items", payload) if isinstance(payload, dict) else payload
        rows = [normalize_row(r, now_str) for r in items if isinstance(r, dict)]
        return [r for r in rows if r]

    reader = csv.DictReader(io.StringIO(raw))
    rows = [normalize_row(r, now_str) for r in reader]
    return [r for r in rows if r]


def main() -> None:
    now_tw = datetime.now(TZ_TW)
    today_str = now_tw.strftime("%Y-%m-%d")
    now_str = now_tw.strftime("%Y-%m-%d %H:%M:%S")

    existing = []
    if DATA_PATH.exists():
        loaded = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        if isinstance(loaded, list):
            existing = [normalize_row(r, now_str) for r in loaded if isinstance(r, dict)]
            existing = [r for r in existing if r]

    source_url = os.environ.get("SOURCE_URL", "").strip()
    if source_url:
        try:
            incoming = fetch_remote_rows(source_url, now_str)
            merged_source = incoming
        except Exception as exc:
            print(f"Remote fetch failed, fallback to local data.json: {exc}")
            merged_source = existing
    else:
        merged_source = existing

    # 以 title + date 去重，並刪除已結束場次（date < today_str）
    deduped = {}
    for item in merged_source:
        if item["date"] < today_str:
            continue
        key = (item["title"].lower(), item["date"])
        item["updatedAt"] = now_str
        deduped[key] = item

    result = sorted(deduped.values(), key=lambda x: (x["date"], x["title"]))
    DATA_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(result)} active exhibitions (cutoff >= {today_str}, utc={datetime.now(timezone.utc).isoformat()}).")


if __name__ == "__main__":
    main()

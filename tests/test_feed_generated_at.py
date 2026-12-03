"""Every published Wager* feed carries a parseable source stamp."""
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def test_all_wager_feeds_have_timezone_aware_generated_at():
    for name in (
        "book-feed.json",
        "cards-feed.json",
        "pools-feed.json",
        "proposals-feed.json",
        "wallets-feed.json",
        "settlement-report.json",
    ):
        feed = json.loads((DATA / name).read_text())
        stamp = feed.get("generated_at")
        assert isinstance(stamp, str) and stamp, f"{name}: generated_at missing"
        parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        assert parsed.tzinfo is not None, f"{name}: generated_at lacks timezone"

"""Pools feed card-reference regression tests."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "scripts" / "generate_pools_feed.py"


def _event(seq, wallet_id, *, pool_class=None, card_ref=None, card_moniker=None):
    return {
        "seq": seq,
        "wallet_id": wallet_id,
        "type": "wallet_provisioned",
        "pool_class": pool_class,
        "depth": 0,
        "entity_ref": wallet_id.removeprefix("pool:"),
        "display": card_moniker or wallet_id,
        "card_ref": card_ref,
        "card_moniker": card_moniker,
        "members": 0,
        "styles": {"pro_rata": "active"},
        "balance_after": 0,
        "receipt": {"payload_hash": f"hash-{seq}"},
    }


def _generate(tmp_path, events, cards):
    ledger = tmp_path / "wallet-ledger.jsonl"
    cards_path = tmp_path / "cards-feed.json"
    output = tmp_path / "pools-feed.json"
    ledger.write_text("\n".join(json.dumps(e) for e in events) + "\n")
    cards_path.write_text(json.dumps(cards))
    result = subprocess.run(
        [sys.executable, str(GENERATOR), "--ledger", str(ledger),
         "--cards", str(cards_path), "--out", str(output)],
        capture_output=True, text=True,
    )
    return result, output


def test_legacy_card_moniker_resolves_to_canonical_card_id(tmp_path):
    cards = {"cards": [{"card_id": "heyvern", "moniker_v1": "heyVern",
                        "moniker_v2": "h3yVern"}]}
    events = [_event(1, "pool:heyvern", card_moniker="heyVern")]
    result, output = _generate(tmp_path, events, cards)
    assert result.returncode == 0, result.stderr
    feed = json.loads(output.read_text())
    pool = feed["pools"][0]
    assert pool["card_id"] == "heyvern"
    assert pool["card_id"] is not None
    assert datetime.fromisoformat(feed["generated_at"].replace("Z", "+00:00"))


def test_non_card_pool_does_not_receive_a_synthetic_card_id(tmp_path):
    cards = {"cards": [{"card_id": "heyvern", "moniker_v1": "heyVern"}]}
    events = [_event(1, "pool:provider:alpha", pool_class="provider")]
    result, output = _generate(tmp_path, events, cards)
    assert result.returncode == 0, result.stderr
    pool = json.loads(output.read_text())["pools"][0]
    assert "card_id" not in pool


def test_unresolvable_legacy_card_moniker_fails_closed(tmp_path):
    cards = {"cards": [{"card_id": "heyvern", "moniker_v1": "heyVern"}]}
    events = [_event(1, "pool:unknown", card_moniker="unknown-card")]
    result, _ = _generate(tmp_path, events, cards)
    assert result.returncode != 0
    assert "has no matching card" in result.stderr


def test_explicit_unknown_card_ref_fails_closed(tmp_path):
    cards = {"cards": [{"card_id": "heyvern", "moniker_v1": "heyVern"}]}
    events = [_event(1, "pool:heyvern", card_ref="missing-card",
                     card_moniker="heyVern")]
    result, _ = _generate(tmp_path, events, cards)
    assert result.returncode != 0
    assert "does not resolve" in result.stderr

"""Checks on the committed processed and curated data (no download needed)."""
from pathlib import Path

import pandas as pd

from maceio.census import AFFECTED, key, summary

ROOT = Path(__file__).resolve().parents[1]
TABLE = pd.read_csv(ROOT / "data/processed/bairros_2010_2022.csv")


def test_all_bairros_matched_between_censuses():
    assert len(TABLE) == 50
    assert TABLE.pop_2010.notna().all() and TABLE.pop_2022.notna().all()


def test_city_totals_close_to_official():
    # Official IBGE totals: 932,748 (2010) and 957,916 (2022). Bairro sums differ slightly
    # (sectors without a bairro in 2010; 2022 bairro aggregates were revised).
    assert abs(TABLE.pop_2010.sum() - 932_748) / 932_748 < 0.002
    assert abs(TABLE.pop_2022.sum() - 957_916) / 957_916 < 0.01


def test_affected_flags_and_headline_numbers():
    assert set(TABLE[TABLE.affected].bairro) == set(AFFECTED)
    mutange = TABLE.set_index("bairro").loc["Mutange"]
    assert mutange.pop_2022 == 0 and mutange.pop_2010 > 2000
    s = summary(TABLE)
    assert s["affected_change_pct"] < -40 < 0 < s["rest_change_pct"]
    assert s["missing_vs_expected"] > s["affected_lost"]


def test_name_key_handles_accents():
    assert key("Guaxumã") == key("Guaxuma") == "guaxuma"


def test_every_curated_row_has_a_source():
    for f in ["money.csv", "timeline.csv", "pcf_paid_over_time.csv"]:
        d = pd.read_csv(ROOT / "data/curated" / f)
        assert d.source_url.str.startswith("https://").all(), f


def test_money_and_cavities_are_consistent():
    m = pd.read_csv(ROOT / "data/curated/money.csv").set_index("id")
    assert m.loc["pf_estimate", "amount_brl"] / m.loc["anm_fines", "amount_brl"] == 1_000_000
    assert pd.read_csv(ROOT / "data/curated/cavities.csv")["count"].sum() == 35
    paid = pd.read_csv(ROOT / "data/curated/pcf_paid_over_time.csv")
    assert paid.paid_brl.is_monotonic_increasing

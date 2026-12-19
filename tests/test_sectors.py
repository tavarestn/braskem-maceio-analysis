from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1] / "data/processed"
S = pd.read_csv(ROOT / "setores_2010_2022.csv", dtype={"CD_GEOCODI": str})
P = pd.read_csv(ROOT / "perfil_2010_por_zona.csv", index_col=0)
SENS = pd.read_csv(ROOT / "sensibilidade_limiar.csv")


def test_sector_totals_match_official_2010():
    assert S.pop_2010.sum() == 932_748          # IBGE official 2010 population of Maceió
    assert len(S) == S.CD_GEOCODI.nunique()


def test_interpolation_preserves_2022_population():
    assert abs(S.pop_2022_est.sum() - 957_916) / 957_916 < 0.01


def test_emptied_area_lost_almost_everyone():
    e = P.loc["Área esvaziada"]
    assert e.pop_2010 > 25_000 and e.pop_2022_est / e.pop_2010 < 0.05


def test_emptied_area_is_concentrated_in_affected_bairros():
    outside = S[S.emptied & (S.zone == "Resto da cidade")].pop_2010.sum()
    inside = S[S.zone == "Área esvaziada"].pop_2010.sum()
    assert inside > 5 * outside


def test_result_is_robust_to_threshold():
    assert SENS.pop_2010.is_monotonic_increasing
    assert SENS.pop_2010.min() > 25_000 and SENS.pop_2010.max() < 35_000

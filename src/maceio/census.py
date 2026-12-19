"""Population and housing change by neighbourhood (bairro), IBGE Census 2010 vs 2022.

2010: Resultados do Universo por setor censitário (Pessoa13 V001 = resident persons),
aggregated to bairro.  2022: Agregados por bairro (V0001 = total persons,
V0002 = total dwellings, V0007 = occupied private dwellings).
"""
from __future__ import annotations

import glob
import unicodedata
from pathlib import Path

import pandas as pd

MACEIO = "2704302"
# Neighbourhoods named in the relocation agreements and the Civil Defence risk map.
AFFECTED = ["Pinheiro", "Mutange", "Bebedouro", "Bom Parto", "Farol"]


def key(name: str) -> str:
    """Accent- and case-insensitive key so 2010 and 2022 names line up (Guaxumã/Guaxuma)."""
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower()
    return " ".join(s.split())


def _read(path: str | Path) -> pd.DataFrame:
    for enc in ("utf-8", "latin1"):
        try:
            return pd.read_csv(path, sep=";", dtype=str, encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(path)


def population_2010(csv_dir: str | Path) -> pd.DataFrame:
    """Resident population by bairro in 2010 from the sector-level universe files."""
    basico = _read(Path(csv_dir) / "Basico_AL.csv")
    pessoa = _read(Path(csv_dir) / "Pessoa13_AL.csv")
    basico = basico[basico["Cod_municipio"] == MACEIO]
    pessoa = pessoa[["Cod_setor", "V001"]].rename(columns={"V001": "residents"})
    m = basico[["Cod_setor", "Nome_do_bairro"]].merge(pessoa, on="Cod_setor", how="left")
    m["pop_2010"] = pd.to_numeric(m["residents"], errors="coerce").fillna(0)
    out = m.groupby("Nome_do_bairro", as_index=False)["pop_2010"].sum()
    out = out[~out["Nome_do_bairro"].str.contains("demais setores", case=False)]
    out["key"] = out["Nome_do_bairro"].map(key)
    return out.rename(columns={"Nome_do_bairro": "bairro_2010"})


def bairros_2022(gpkg: str | Path):
    """Maceió bairro polygons with 2022 counts (IBGE 'malha com atributos')."""
    import geopandas as gpd

    g = gpd.read_file(gpkg, where=f"CD_MUN='{MACEIO}'")
    g = g.rename(columns={"v0001": "pop_2022", "v0002": "dwellings_2022", "v0007": "occupied_2022"})
    for c in ("pop_2022", "dwellings_2022", "occupied_2022", "AREA_KM2"):
        g[c] = pd.to_numeric(g[c], errors="coerce").fillna(0)
    # The 2022 mesh splits Pontal da Barra in two polygons: dissolve by name.
    g = g.dissolve(by="NM_BAIRRO", aggfunc={"pop_2022": "sum", "dwellings_2022": "sum",
                                             "occupied_2022": "sum", "AREA_KM2": "sum"}).reset_index()
    g["key"] = g["NM_BAIRRO"].map(key)
    return g


def compare(pop10: pd.DataFrame, g22) -> pd.DataFrame:
    """One row per bairro: population change and vacancy, flagged if affected."""
    df = pd.DataFrame(g22.drop(columns="geometry")).merge(pop10[["key", "pop_2010"]], on="key", how="left")
    df["change"] = df["pop_2022"] - df["pop_2010"]
    df["change_pct"] = 100 * df["change"] / df["pop_2010"]
    df["vacant_share_pct"] = 100 * (1 - df["occupied_2022"] / df["dwellings_2022"].where(df["dwellings_2022"] > 0))
    df["affected"] = df["NM_BAIRRO"].isin(AFFECTED)
    cols = ["NM_BAIRRO", "affected", "pop_2010", "pop_2022", "change", "change_pct",
            "dwellings_2022", "occupied_2022", "vacant_share_pct", "AREA_KM2"]
    out = df[cols].rename(columns={"NM_BAIRRO": "bairro", "AREA_KM2": "area_km2"})
    return out.sort_values("change").reset_index(drop=True)


def summary(df: pd.DataFrame) -> dict:
    a, rest = df[df.affected], df[~df.affected]
    return {
        "city_2010": int(df.pop_2010.sum()), "city_2022": int(df.pop_2022.sum()),
        "affected_2010": int(a.pop_2010.sum()), "affected_2022": int(a.pop_2022.sum()),
        "affected_lost": int(a.pop_2010.sum() - a.pop_2022.sum()),
        "affected_change_pct": round(100 * (a.pop_2022.sum() / a.pop_2010.sum() - 1), 1),
        "rest_change_pct": round(100 * (rest.pop_2022.sum() / rest.pop_2010.sum() - 1), 1),
        # If the affected bairros had grown like the rest of the city, how many people would live there?
        "affected_expected_2022": int(round(a.pop_2010.sum() * rest.pop_2022.sum() / rest.pop_2010.sum())),
        "missing_vs_expected": int(round(a.pop_2010.sum() * rest.pop_2022.sum() / rest.pop_2010.sum() - a.pop_2022.sum())),
        "affected_vacant_share_pct": round(100 * (1 - a.occupied_2022.sum() / a.dwellings_2022.sum()), 1),
        "rest_vacant_share_pct": round(100 * (1 - rest.occupied_2022.sum() / rest.dwellings_2022.sum()), 1),
    }


def find_2010_dir(root: str | Path) -> Path:
    return Path(glob.glob(str(Path(root) / "**" / "Basico_AL.csv"), recursive=True)[0]).parent

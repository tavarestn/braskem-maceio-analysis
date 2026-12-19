"""Census-sector analysis: where exactly people left, and who they were in 2010.

Census sectors (setores censitários) changed between 2010 and 2022, so 2022 population is
moved onto 2010 sector polygons by *areal interpolation*: each 2022 sector's residents are
split across the 2010 sectors it overlaps, in proportion to overlapping area. This assumes
people are spread evenly inside a 2022 sector, which is a known simplification.

A 2010 sector counts as *emptied* when it had at least MIN_POP_2010 residents and its
interpolated 2022 population is below EMPTIED_SHARE of the 2010 figure.
"""
from __future__ import annotations

import glob
from pathlib import Path

import pandas as pd

MACEIO = "2704302"
METRIC_CRS = 31985  # SIRGAS 2000 / UTM zone 25S, metres
MIN_POP_2010 = 50
EMPTIED_SHARE = 0.2
AFFECTED = ["Pinheiro", "Mutange", "Bebedouro", "Bom Parto", "Farol"]


def _num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(",", ".", regex=False), errors="coerce")


def _read(path) -> pd.DataFrame:
    for enc in ("utf-8", "latin1"):
        try:
            return pd.read_csv(path, sep=";", dtype=str, encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(path)


def sectors_2010(shp: str | Path, csv_dir: str | Path):
    """2010 sector polygons with residents, households, income and colour/race."""
    import geopandas as gpd

    g = gpd.read_file(shp)
    g = g[g["CD_GEOCODM"] == MACEIO][["CD_GEOCODI", "NM_BAIRRO", "geometry"]]
    csv_dir = Path(csv_dir)
    b = _read(csv_dir / "Basico_AL.csv")
    b = b[b["Cod_municipio"] == MACEIO]
    b = pd.DataFrame({
        "CD_GEOCODI": b["Cod_setor"],
        "households_2010": _num(b["V001"]),
        "income_head_2010": _num(b["V005"]),  # mean monthly nominal income of household heads, R$ of 2010
    })
    p13 = _read(csv_dir / "Pessoa13_AL.csv")[["Cod_setor", "V001"]]
    p13 = pd.DataFrame({"CD_GEOCODI": p13["Cod_setor"], "pop_2010": _num(p13["V001"])})
    p3 = _read(csv_dir / "Pessoa03_AL.csv")
    race = pd.DataFrame({
        "CD_GEOCODI": p3["Cod_setor"], "race_total": _num(p3["V001"]), "white": _num(p3["V002"]),
        "black": _num(p3["V003"]), "brown": _num(p3["V005"]),
    })
    g = g.merge(b, on="CD_GEOCODI", how="left").merge(p13, on="CD_GEOCODI", how="left")
    g = g.merge(race, on="CD_GEOCODI", how="left")
    return g.fillna({"pop_2010": 0, "households_2010": 0})


def sectors_2022(shp: str | Path, basico_csv: str | Path):
    """2022 sector polygons with residents, dwellings and occupied dwellings."""
    import geopandas as gpd

    g = gpd.read_file(shp)
    g = g[g["CD_MUN"] == MACEIO][["CD_SETOR", "NM_BAIRRO", "geometry"]]
    d = _read(basico_csv)
    d = d[d["CD_MUN"] == MACEIO]
    d = pd.DataFrame({"CD_SETOR": d["CD_SETOR"], "pop_2022": _num(d["v0001"]),
                      "dwellings_2022": _num(d["v0002"]), "occupied_2022": _num(d["v0007"])})
    return g.merge(d, on="CD_SETOR", how="left").fillna({"pop_2022": 0, "dwellings_2022": 0, "occupied_2022": 0})


def interpolate(s10, s22):
    """Add pop_2022_est to each 2010 sector by area-weighted interpolation of 2022 sectors."""
    import geopandas as gpd

    a = s10.to_crs(METRIC_CRS)
    b = s22.to_crs(METRIC_CRS)[["CD_SETOR", "pop_2022", "geometry"]].copy()
    b["area_22"] = b.geometry.area
    pieces = gpd.overlay(a[["CD_GEOCODI", "geometry"]], b, how="intersection", keep_geom_type=True)
    pieces["w"] = pieces.geometry.area / pieces["area_22"]
    est = (pieces["pop_2022"] * pieces["w"]).groupby(pieces["CD_GEOCODI"]).sum().rename("pop_2022_est")
    out = s10.merge(est, on="CD_GEOCODI", how="left").fillna({"pop_2022_est": 0})
    out["ratio"] = out["pop_2022_est"] / out["pop_2010"].where(out["pop_2010"] > 0)
    out["emptied"] = (out["pop_2010"] >= MIN_POP_2010) & (out["ratio"] < EMPTIED_SHARE)
    out["in_affected_bairros"] = out["NM_BAIRRO"].isin(AFFECTED)
    out["zone"] = "Resto da cidade"
    out.loc[out.in_affected_bairros, "zone"] = "Bairros atingidos, fora da área esvaziada"
    out.loc[out.in_affected_bairros & out.emptied, "zone"] = "Área esvaziada"
    return out


def profile(s) -> pd.DataFrame:
    """2010 profile of residents by zone: people, households, income, colour/race."""
    def agg(d):
        hh = d["households_2010"].sum()
        rt = d["race_total"].sum()
        return pd.Series({
            "sectors": len(d),
            "pop_2010": d["pop_2010"].sum(),
            "pop_2022_est": d["pop_2022_est"].sum(),
            "households_2010": hh,
            "income_head_2010": (d["income_head_2010"] * d["households_2010"]).sum() / hh if hh else float("nan"),
            "black_or_brown_pct": 100 * (d["black"].sum() + d["brown"].sum()) / rt if rt else float("nan"),
            "white_pct": 100 * d["white"].sum() / rt if rt else float("nan"),
        })

    order = ["Área esvaziada", "Bairros atingidos, fora da área esvaziada", "Resto da cidade"]
    rows = [agg(s[s.zone == z]).rename(z) for z in order]
    return pd.DataFrame(rows)


def other_emptied(s) -> pd.DataFrame:
    """Emptied sectors outside the affected bairros, grouped by bairro (a robustness check)."""
    d = s[s.emptied & ~s.in_affected_bairros]
    return (d.groupby("NM_BAIRRO")[["pop_2010", "pop_2022_est"]].sum()
            .assign(sectors=d.groupby("NM_BAIRRO").size()).sort_values("pop_2010", ascending=False))


def find(root, pattern) -> Path:
    return Path(glob.glob(str(Path(root) / "**" / pattern), recursive=True)[0])


def sensitivity(s10, s22_interp, shares=(0.1, 0.2, 0.3, 0.5)) -> pd.DataFrame:
    """How the emptied-area headcount changes with the threshold."""
    rows = []
    for t in shares:
        m = (s22_interp["pop_2010"] >= MIN_POP_2010) & (s22_interp["ratio"] < t) & s22_interp["in_affected_bairros"]
        d = s22_interp[m]
        rows.append({"threshold": t, "sectors": int(m.sum()), "pop_2010": int(d.pop_2010.sum()),
                     "households_2010": int(d.households_2010.sum()), "pop_2022_est": round(d.pop_2022_est.sum())})
    return pd.DataFrame(rows)

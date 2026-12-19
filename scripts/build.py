"""Download IBGE census files (if missing), build processed tables and all figures.

Usage:  python scripts/build.py            # uses data/raw cache, downloads what is missing
"""
from __future__ import annotations

import json
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from maceio import census, charts  # noqa: E402

RAW = ROOT / "data" / "raw"
IBGE = "https://ftp.ibge.gov.br/Censos"
FILES = {
    "bairros2022.gpkg": f"{IBGE}/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/malha_com_atributos/bairros/gpkg/BR/BR_bairros_CD2022.gpkg",
    "al2010.zip": f"{IBGE}/Censo_Demografico_2010/Resultados_do_Universo/Agregados_por_Setores_Censitarios/AL_20260615.zip",
}


def fetch():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        dest = RAW / name
        if not dest.exists():
            print("downloading", url)
            urllib.request.urlretrieve(url, dest)
    if not (RAW / "al2010").exists():
        with zipfile.ZipFile(RAW / "al2010.zip") as z:
            z.extractall(RAW / "al2010")


def main():
    fetch()
    pop10 = census.population_2010(census.find_2010_dir(RAW / "al2010"))
    g = census.bairros_2022(RAW / "bairros2022.gpkg")
    table = census.compare(pop10, g)
    out = ROOT / "data" / "processed"
    out.mkdir(parents=True, exist_ok=True)
    table.round(2).to_csv(out / "bairros_2010_2022.csv", index=False)
    summary = census.summary(table)
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))

    geo = g.merge(table[["bairro", "pop_2010", "change", "change_pct", "affected", "vacant_share_pct"]],
                  left_on="NM_BAIRRO", right_on="bairro")
    small = geo[["bairro", "affected", "pop_2010", "pop_2022", "change_pct", "geometry"]].copy()
    small["geometry"] = small.geometry.simplify(0.0002)
    small.to_file(out / "bairros_maceio.geojson", driver="GeoJSON")

    fig = ROOT / "docs" / "figures"
    fig.mkdir(parents=True, exist_ok=True)
    cur = ROOT / "data" / "curated"
    charts.population_drop(table, fig / "01_queda_populacao.png")
    charts.population_map(geo, fig / "02_mapa_variacao.png")
    charts.the_bill(pd.read_csv(cur / "money.csv"), fig / "03_a_conta.png")
    charts.paid_over_time(pd.read_csv(cur / "pcf_paid_over_time.csv"), fig / "04_indenizacoes.png")
    charts.cavities(pd.read_csv(cur / "cavities.csv"), fig / "05_minas.png")
    charts.timeline(pd.read_csv(cur / "timeline.csv"), fig / "06_linha_do_tempo.png")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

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

from maceio import census, charts, sectors  # noqa: E402

RAW = ROOT / "data" / "raw"
IBGE = "https://ftp.ibge.gov.br/Censos"
GEO = "https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais"
FILES = {
    "bairros2022.gpkg": f"{IBGE}/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/malha_com_atributos/bairros/gpkg/BR/BR_bairros_CD2022.gpkg",
    "al2010.zip": f"{IBGE}/Censo_Demografico_2010/Resultados_do_Universo/Agregados_por_Setores_Censitarios/AL_20260615.zip",
    "al_set10.zip": f"{GEO}/censo_2010/setores_censitarios_shp/al/al_setores_censitarios.zip",
    "al_set22.zip": f"{GEO}/censo_2022/setores/shp/UF/AL_setores_CD2022.zip",
    "basico_set22.zip": f"{IBGE}/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Setor_csv/Agregados_por_setores_basico_BR_20260520.zip",
}
UNZIP = {"al2010.zip": "al2010", "al_set10.zip": "set10", "al_set22.zip": "set22", "basico_set22.zip": "bset22"}


def fetch():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        dest = RAW / name
        if not dest.exists():
            print("downloading", url)
            urllib.request.urlretrieve(url, dest)
    for zname, folder in UNZIP.items():
        if not (RAW / folder).exists():
            with zipfile.ZipFile(RAW / zname) as z:
                z.extractall(RAW / folder)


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
    # --- sector level ---
    s10 = sectors.sectors_2010(sectors.find(RAW / "set10", "*.shp"), census.find_2010_dir(RAW / "al2010"))
    s22 = sectors.sectors_2022(sectors.find(RAW / "set22", "*.shp"), sectors.find(RAW / "bset22", "*.csv"))
    s = sectors.interpolate(s10, s22)
    prof = sectors.profile(s)
    prof.round(1).to_csv(out / "perfil_2010_por_zona.csv")
    sectors.sensitivity(s10, s).to_csv(out / "sensibilidade_limiar.csv", index=False)
    sectors.other_emptied(s).round(0).to_csv(out / "setores_esvaziados_fora_dos_bairros.csv")
    cols = ["CD_GEOCODI", "NM_BAIRRO", "zone", "emptied", "pop_2010", "pop_2022_est", "households_2010",
            "income_head_2010", "white", "black", "brown", "race_total"]
    s[cols].round(1).to_csv(out / "setores_2010_2022.csv", index=False)
    gs = s[cols + ["geometry"]].copy()
    gs["geometry"] = gs.geometry.simplify(0.00005)
    gs[gs.in_affected_bairros if "in_affected_bairros" in gs else gs.NM_BAIRRO.isin(census.AFFECTED)].to_file(
        out / "setores_bairros_atingidos.geojson", driver="GeoJSON")
    charts.emptied_map(s, g, fig / "07_area_esvaziada.png")
    charts.who_left(prof, fig / "08_quem_morava.png")
    summary.update({
        "emptied_sectors": int((s.zone == "Área esvaziada").sum()),
        "emptied_pop_2010": int(prof.loc["Área esvaziada", "pop_2010"]),
        "emptied_pop_2022_est": int(round(prof.loc["Área esvaziada", "pop_2022_est"])),
        "emptied_households_2010": int(prof.loc["Área esvaziada", "households_2010"]),
    })
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

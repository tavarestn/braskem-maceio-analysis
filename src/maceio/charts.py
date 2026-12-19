"""Static figures for the README (PNG). One message per chart, labels in Portuguese."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
HIGHLIGHT, NEUTRAL = "#f47230", "#bdbdbd"   # affected vs other bairros
BLUE = "#257de0"
DIVERGING = LinearSegmentedColormap.from_list("loss_gain", ["#a8400f", "#f47230", "#efefef", "#6aabf1", "#1757ac"])
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
SOURCE_STYLE = dict(fontsize=8, color=INK2)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "figure.dpi": 150, "text.parse_math": False, "savefig.bbox": "tight", "savefig.facecolor": "white",
})


def brl(v: float) -> str:
    if v >= 1e9:
        return f"R$ {v / 1e9:.1f} bi".replace(".", ",")
    if v >= 1e6:
        return f"R$ {v / 1e6:.0f} mi"
    return f"R$ {v / 1e3:.0f} mil"


def legend(fig, x, y, items):
    """Coloured squares followed by text in ink colour (identity never colour-alone)."""
    for col, lab in items:
        fig.text(x, y, "■", color=col, fontsize=11, va="center")
        fig.text(x + 0.025, y, lab, color=INK2, fontsize=8.5, va="center")
        x += 0.025 + 0.0115 * len(lab) + 0.03


def _title(fig, title, subtitle):
    fig.text(0.01, 1.04, title, fontsize=14, weight="bold", color=INK, ha="left")
    fig.text(0.01, 0.995, subtitle, fontsize=10, color=INK2, ha="left")


def population_drop(df: pd.DataFrame, out: Path):
    """Horizontal bars: 20 bairros with the largest % change, affected highlighted."""
    d = df.dropna(subset=["change_pct"]).sort_values("change_pct").head(20).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 6.4))
    colors = [HIGHLIGHT if a else NEUTRAL for a in d.affected]
    ax.barh(d.bairro, d.change_pct, color=colors, height=0.7)
    for y, (v, p10, p22) in enumerate(zip(d.change_pct, d.pop_2010, d.pop_2022)):
        ax.text(v - 1.5, y, f"{v:.0f}%  ({int(p10):,} → {int(p22):,})".replace(",", "."),
                va="center", ha="right", fontsize=8, color=INK)
    ax.set_xlim(-130, 0)
    ax.set_xticks([-100, -75, -50, -25, 0])
    ax.set_xticklabels(["-100%", "-75%", "-50%", "-25%", "0"])
    ax.xaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    _title(fig, "Mutange ficou sem nenhum morador",
           "Variação da população por bairro de Maceió, Censo 2010 → 2022 (20 maiores quedas)")
    legend(fig, 0.01, -0.01, [(HIGHLIGHT, "bairros atingidos pelo afundamento"), (NEUTRAL, "demais bairros")])
    fig.text(0.01, -0.05, "Fonte: IBGE, Censo 2010 (setores) e Censo 2022 (agregados por bairro).", **SOURCE_STYLE)
    fig.savefig(out)
    plt.close(fig)


def population_map(g, out: Path):
    """Choropleth of % change: whole city (left) and a zoom on the affected zone (right)."""
    norm = TwoSlopeNorm(vmin=-100, vcenter=0, vmax=100)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 7), gridspec_kw={"width_ratios": [1, 1.25]})
    zone = g[g.affected]
    minx, miny, maxx, maxy = zone.total_bounds
    pad = 0.012
    for ax in (a1, a2):
        g.plot(column=g["change_pct"].clip(-100, 100), cmap=DIVERGING, norm=norm, ax=ax,
               edgecolor="white", linewidth=0.6)
        zone.boundary.plot(ax=ax, color=INK, linewidth=1.3)
        ax.set_axis_off()
    a1.add_patch(plt.Rectangle((minx - pad, miny - pad), maxx - minx + 2 * pad, maxy - miny + 2 * pad,
                               fill=False, edgecolor=INK, linestyle="--", linewidth=1))
    a2.set_xlim(minx - pad, maxx + pad)
    a2.set_ylim(miny - pad, maxy + pad)
    offsets = {"Bebedouro": (-60, 25), "Mutange": (-75, -5), "Pinheiro": (55, 30),
               "Bom Parto": (-70, -30), "Farol": (60, -20)}
    for _, r in zone.iterrows():
        p = r.geometry.representative_point()
        a2.annotate(f"{r.bairro}\n{r.change_pct:+.0f}%", (p.x, p.y), xytext=offsets.get(r.bairro, (40, 0)),
                    textcoords="offset points", fontsize=9, weight="bold", color=INK, ha="center",
                    arrowprops=dict(arrowstyle="-", color=INK, linewidth=0.8),
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.9))
    a1.set_title("Maceió inteira", fontsize=10, color=INK2, loc="left")
    a2.set_title("Zoom nos bairros atingidos", fontsize=10, color=INK2, loc="left")
    sm = plt.cm.ScalarMappable(norm=norm, cmap=DIVERGING)
    cax = fig.add_axes([0.25, 0.06, 0.5, 0.025])
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal", ticks=[-100, -50, 0, 50, 100])
    cb.ax.set_xticklabels(["-100%", "-50%", "0", "+50%", "+100% ou mais"])
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=8, colors=INK2)
    _title(fig, "Onde Maceió esvaziou",
           "Variação da população por bairro, 2010 → 2022. Laranja = perdeu moradores; azul = ganhou. Contorno preto: bairros atingidos.")
    fig.text(0.01, 0.0, "Fonte: IBGE, Censo 2010 e 2022; malha de bairros 2022. O Farol só tem uma parte dentro da área de risco.",
             **SOURCE_STYLE)
    fig.savefig(out)
    plt.close(fig)


def the_bill(money: pd.DataFrame, out: Path):
    """Log-scale bars: fines vs payments vs estimates. Log scale is stated on the chart."""
    order = ["anm_fines", "ima_fines_2023", "state_agreement", "city_agreement", "pcf_paid", "dpu_claim", "pf_estimate"]
    d = money.set_index("id").loc[order].reset_index()
    kind_color = {"fine": HIGHLIGHT, "agreement": BLUE, "paid": BLUE, "claim": NEUTRAL, "estimate": NEUTRAL}
    fig, ax = plt.subplots(figsize=(8.4, 5))
    y = np.arange(len(d))[::-1]
    ax.barh(y, d.amount_brl, color=[kind_color[c] for c in d.category], height=0.62)
    ax.set_xscale("log")
    ax.set_xlim(1e4, 4e11)
    for yi, v, lab in zip(y, d.amount_brl, d.label_pt):
        ax.text(v * 1.25, yi, brl(v), va="center", fontsize=9, weight="bold", color=INK)
        ax.text(1.15e4, yi + 0.42, lab, va="center", fontsize=8.5, color=INK)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.xaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.set_xticks([1e4, 1e6, 1e8, 1e10])
    ax.set_xticklabels(["R$ 10 mil", "R$ 1 mi", "R$ 100 mi", "R$ 10 bi"])
    _title(fig, "R$ 40 mil em multas federais. R$ 40 bilhões de prejuízo estimado.",
           "Valores públicos do caso em escala logarítmica (cada linha da grade = 100×). A distância entre a primeira e a última barra é de 1 milhão de vezes.")
    legend(fig, 0.01, -0.03, [(HIGHLIGHT, "multas"), (BLUE, "acordos e pagamentos"),
                              (NEUTRAL, "pedidos e estimativas ainda não julgados")])
    fig.text(0.01, -0.08, "Fontes: ANM na CPI do Senado (2024), IMA/AL (2023), Braskem (releases 3T25 e 2T26), DPU (2026), PF via Folhapress (2026).",
             **SOURCE_STYLE)
    fig.savefig(out)
    plt.close(fig)


def paid_over_time(p: pd.DataFrame, out: Path):
    p = p.assign(date=pd.to_datetime(p.date))
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.plot(p.date, p.paid_brl / 1e9, color=BLUE, linewidth=2, marker="o", markersize=7)
    for d, v in zip(p.date, p.paid_brl):
        ax.annotate(brl(v), (d, v / 1e9), textcoords="offset points", xytext=(0, 10), ha="center", fontsize=9, color=INK)
    ax.set_ylim(0, 5)
    ax.set_ylabel("R$ bilhões, acumulado")
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    _title(fig, "O valor pago aos moradores praticamente parou de subir em 2024",
           "Acumulado do Programa de Compensação Financeira. Em jun/2026, 99,7% dos pedidos já tinham sido pagos.")
    fig.text(0.01, -0.04, "Pontos são os números divulgados pela empresa; entre eles a linha só liga os pontos.\n"
             "Fontes: Braskem via imprensa (2022, 2023, 2024) e release do 2T26.", **SOURCE_STYLE)
    fig.savefig(out)
    plt.close(fig)


def cavities(c: pd.DataFrame, out: Path):
    """Waffle of the 35 cavities by status (counts are small and must be exact)."""
    palette = ["#257de0", "#6aabf1", "#00b894", "#f2a600", "#bdbdbd", "#f47230"]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.set_position([0.02, 0.1, 0.45, 0.75])
    i = 0
    for (lab, n), col in zip(zip(c.status_pt, c["count"]), palette):
        for _ in range(int(n)):
            ax.add_patch(plt.Rectangle((i % 7 * 1.1, -(i // 7) * 1.1), 1, 1, color=col))
            i += 1
    ax.set_xlim(-0.2, 7.8)
    ax.set_ylim(-4.6, 1.2)
    ax.set_aspect("equal")
    ax.set_axis_off()
    for k, ((lab, n), col) in enumerate(zip(zip(c.status_pt, c["count"]), palette)):
        fig.text(0.52, 0.78 - k * 0.1, "■", color=col, fontsize=12)
        fig.text(0.55, 0.78 - k * 0.1, f"{n}  {lab}", color=INK, fontsize=9)
    _title(fig, "As 35 minas de sal-gema, uma a uma", "Situação das cavidades em junho de 2026, segundo a empresa")
    fig.text(0.01, 0.0, "Fonte: Braskem, release do 2T26 (SEC 6-K).", **SOURCE_STYLE)
    fig.savefig(out)
    plt.close(fig)


def timeline(t: pd.DataFrame, out: Path):
    t = t.assign(date=pd.to_datetime(t.date)).query("date.dt.year >= 2018").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.axvline(0, color=GRID, linewidth=2)
    for i, r in t.iterrows():
        y = -i
        ax.plot(0, y, "o", color=HIGHLIGHT if "multa" in r.event_pt.lower() or "mina 18" in r.event_pt else BLUE, markersize=7)
        ax.text(-0.12, y, f"{MESES[r.date.month - 1]} {r.date.year}", ha="right", va="center", fontsize=9, color=INK2)
        ax.text(0.14, y, r.event_pt, ha="left", va="center", fontsize=9, color=INK)
    ax.set_xlim(-1.2, 6)
    ax.set_axis_off()
    _title(fig, "Do tremor ao banco dos réus", "Marcos do caso, 2018–2026")
    fig.text(0.01, 0.02, "Fontes: SGB, USP, CNJ, Senado, Braskem, Justiça Federal via imprensa. Links em data/curated/timeline.csv.",
             **SOURCE_STYLE)
    fig.savefig(out)
    plt.close(fig)


ZONE_COLORS = {"Área esvaziada": HIGHLIGHT, "Bairros atingidos, fora da área esvaziada": "#f9c3a3",
               "Resto da cidade": NEUTRAL}


def emptied_map(s, bairros, out: Path):
    """2010 sectors coloured by zone, zoomed on the affected bairros."""
    fig, ax = plt.subplots(figsize=(8, 8))
    for z, col in ZONE_COLORS.items():
        s[s.zone == z].plot(ax=ax, color=col, edgecolor="white", linewidth=0.3)
    s[s.emptied & ~s.in_affected_bairros].plot(ax=ax, color="#8c8c8c", edgecolor="white", linewidth=0.3)
    aff = bairros[bairros.NM_BAIRRO.isin(["Pinheiro", "Mutange", "Bebedouro", "Bom Parto", "Farol"])]
    aff.boundary.plot(ax=ax, color=INK, linewidth=1)
    minx, miny, maxx, maxy = aff.total_bounds
    ax.set_xlim(minx - 0.01, maxx + 0.01)
    ax.set_ylim(miny - 0.01, maxy + 0.01)
    for _, r in aff.iterrows():
        p = r.geometry.representative_point()
        ax.text(p.x, p.y, r.NM_BAIRRO, fontsize=8.5, weight="bold", color=INK, ha="center",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    ax.set_axis_off()
    legend(fig, 0.01, 0.06, [(HIGHLIGHT, "área esvaziada"), ("#f9c3a3", "resto dos bairros atingidos"),
                             (NEUTRAL, "resto da cidade")])
    _title(fig, "Quarteirão por quarteirão: onde não sobrou quase ninguém",
           "Setores censitários de 2010 que perderam mais de 80% dos moradores até 2022")
    fig.text(0.01, 0.02, "Fonte: IBGE, Censos 2010 e 2022 (setores), população de 2022 interpolada por área. "
             "Contorno preto: limites dos bairros.", **SOURCE_STYLE)
    fig.savefig(out)
    plt.close(fig)


def who_left(p: pd.DataFrame, out: Path):
    """Small multiples: income of household head and share black or brown, by zone."""
    labels = ["Área esvaziada", "Resto dos bairros\natingidos", "Resto da cidade"]
    cols = [ZONE_COLORS[z] for z in p.index]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.8))
    for ax, col, fmt, ttl in [(a1, "income_head_2010", lambda v: f"R$ {v:,.0f}".replace(",", "."),
                               "Renda média do responsável\npelo domicílio (R$ de 2010)"),
                              (a2, "black_or_brown_pct", lambda v: f"{v:.0f}%".replace(".", ","),
                               "Moradores pretos\nou pardos")]:
        ax.bar(labels, p[col], color=cols, width=0.6)
        for i, v in enumerate(p[col]):
            ax.text(i, v * 1.02, fmt(v), ha="center", fontsize=9, weight="bold", color=INK)
        ax.set_title(ttl, fontsize=9.5, color=INK, loc="left")
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="x", labelsize=8.5, length=0)
    _title(fig, "Quem morava na área esvaziada se parecia com a média de Maceió",
           "Perfil dos moradores em 2010, antes do afundamento. O Farol e a parte do Pinheiro que ficou puxam a renda do resto dos bairros atingidos para cima.")
    fig.text(0.01, -0.04, "Fonte: IBGE, Censo 2010 (Básico V005; Pessoa03). Valores nominais de 2010.", **SOURCE_STYLE)
    fig.savefig(out)
    plt.close(fig)

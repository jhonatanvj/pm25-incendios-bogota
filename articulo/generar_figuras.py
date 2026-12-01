"""Genera las figuras del artículo (formato IEEE: columna = 3.5 in, página = 7.16 in).

Lee los resultados del notebook principal (resultados/tablas, datos/procesados) y el shapefile.
Uso (desde la carpeta del proyecto o desde articulo/):  python articulo/generar_figuras.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm

RAIZ = Path(__file__).resolve().parent.parent
TABLAS = RAIZ / "resultados" / "tablas"
FIGS = Path(__file__).resolve().parent / "figuras"; FIGS.mkdir(exist_ok=True)
COL, PAG = 3.5, 7.16

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 6.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25, "grid.linewidth": .5,
    "lines.linewidth": 1.1, "lines.markersize": 3.5, "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
})
ESTACIONES_XY = {"CIUDAD BOLIVAR": (4.5779, -74.1663), "KENNEDY": (4.6251, -74.1613), "SAN CRISTOBAL": (4.5725, -74.0838),
                 "TUNAL": (4.5762, -74.1310), "USME": (4.5320, -74.1171)}
NOMBRE = {"CIUDAD BOLIVAR": "Ciudad Bolívar", "KENNEDY": "Kennedy", "SAN CRISTOBAL": "San Cristóbal", "TUNAL": "Tunal", "USME": "Usme"}
COLORES = dict(zip(ESTACIONES_XY, ["#1b6ca8", "#e08214", "#2d8a4e", "#c0392b", "#7d3c98"]))


# ── Fig. 1: mapa de incendios y estaciones ──────────────────────────────────
def fig_mapa():
    import shapefile, pyproj
    shp = RAIZ / "datos" / "crudos" / "incendios" / "Area_Afectada_Evento_Forestal_2009_2025"
    r = shapefile.Reader(str(shp), encoding="utf-8")
    campos = [f[0] for f in r.fields[1:]]
    inc = pd.DataFrame([dict(zip(campos, s.record)) for s in r.iterShapeRecords()])
    def centroide(s):
        p = np.asarray(s.points); partes = list(s.parts) + [len(p)]; A = cx = cy = 0.0
        for a, b in zip(partes[:-1], partes[1:]):
            x, y = p[a:b, 0], p[a:b, 1]; c = x[:-1] * y[1:] - x[1:] * y[:-1]
            A += c.sum() / 2; cx += ((x[:-1] + x[1:]) * c).sum() / 6; cy += ((y[:-1] + y[1:]) * c).sum() / 6
        return (cx / A, cy / A) if A else tuple(p.mean(0))
    xy = np.array([centroide(s) for s in r.shapes()])
    t = pyproj.Transformer.from_crs(pyproj.CRS.from_wkt(Path(str(shp) + ".prj").read_text()), "EPSG:4326", always_xy=True)
    inc["lon"], inc["lat"] = t.transform(xy[:, 0], xy[:, 1])
    inc["fecha"] = pd.to_datetime(inc["FECHA_INCI"])
    p = inc[inc["fecha"].between("2022-01-01", "2024-12-31")]

    fig, ax = plt.subplots(figsize=(COL, 3.3))
    ax.scatter(p["lon"], p["lat"], s=4 + 10 * np.sqrt(p["AREA_AFECT"].clip(lower=0)), c="#d62728", alpha=.5, lw=0,
               label="Incendio 2022–2024 (tamaño según área)")
    tt = np.linspace(0, 2 * np.pi, 200)
    for est, (la, lo) in ESTACIONES_XY.items():
        ax.plot(lo + 10 / (111.32 * np.cos(np.deg2rad(la))) * np.cos(tt), la + 10 / 110.57 * np.sin(tt), c="#1f3b73", lw=.4, alpha=.45)
        ax.scatter(lo, la, marker="^", s=28, c="#1f3b73", zorder=5, edgecolor="white", lw=.4)
        dx, dy = {"KENNEDY": (4, 3), "TUNAL": (4, -8), "CIUDAD BOLIVAR": (-38, -9), "USME": (4, -7), "SAN CRISTOBAL": (4, 3)}[est]
        ax.annotate(NOMBRE[est], (lo, la), textcoords="offset points", xytext=(dx, dy), fontsize=6.5, color="#1f3b73")
    ax.scatter([], [], marker="^", c="#1f3b73", s=28, label="Estación RMCAB (círculo: 10 km)")
    ax.set_aspect(1 / np.cos(np.deg2rad(4.6)))
    ax.set_xlabel("Longitud (°)"); ax.set_ylabel("Latitud (°)")
    ax.legend(loc="upper left", frameon=True, framealpha=.9, edgecolor="none")
    fig.savefig(FIGS / "fig1_mapa.pdf"); plt.close(fig)


# ── Fig. 2: serie de PM2.5 promedio e incendios ─────────────────────────────
def fig_serie():
    d = pd.read_csv(RAIZ / "datos" / "procesados" / "dataset_maestro_espacial.csv", parse_dates=["fecha"])
    c = d.groupby("fecha").agg(pm25=("pm25", "mean"), area=("inc_ciu_area_ha", "first"))
    fig, ax = plt.subplots(figsize=(PAG, 1.9))
    ax.axvspan(pd.Timestamp("2024-01-01"), pd.Timestamp("2024-02-29"), color="0.85", lw=0, label="Episodio regional ene–feb 2024")
    ax.plot(c.index, c["pm25"], color="#1f3b73", lw=.7, label="PM$_{2.5}$ diario (media de 5 estaciones)")
    ax.axhline(37, color="#e08214", ls="--", lw=.8, label="Límite diario Res. 2254/2017 (37 µg/m³)")
    f = c[c["area"] > 0]
    ax.scatter(f.index, f["pm25"], s=5 + 9 * np.sqrt(f["area"]), c="#d62728", alpha=.65, zorder=4, lw=0, label="Día con incendio (tamaño según área)")
    ax.set_ylabel("PM$_{2.5}$ (µg/m³)"); ax.set_xlim(c.index.min(), c.index.max())
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(.5, 1.22), frameon=False, markerscale=.6)
    fig.savefig(FIGS / "fig2_serie.pdf"); plt.close(fig)


# ── Fig. 3: estudio de eventos con banda placebo ────────────────────────────
def fig_eventos():
    fig, axes = plt.subplots(1, 2, figsize=(PAG, 2.0), sharey=True)
    for ax, (arch, tit) in zip(axes, [("estudio_eventos_10km", "(a) Incendio a ≤10 km de la estación"),
                                      ("estudio_eventos_ciudad", "(b) Cualquier incendio en Bogotá")]):
        e = pd.read_csv(TABLAS / f"{arch}.csv")
        ax.fill_between(e["dia"], e["placebo_2.5"], e["placebo_97.5"], color="0.82", lw=0, label="Banda placebo 95 %")
        fuera = (e["anomalia"] > e["placebo_97.5"]) | (e["anomalia"] < e["placebo_2.5"])
        ax.plot(e["dia"], e["anomalia"], "-", color="#c0392b")
        ax.plot(e["dia"][~fuera], e["anomalia"][~fuera], "o", color="#c0392b", mfc="white", label="Eventos reales")
        ax.plot(e["dia"][fuera], e["anomalia"][fuera], "o", color="#c0392b", label="Fuera de la banda")
        ax.axvline(0, color="k", ls=":", lw=.8); ax.axhline(0, color="k", lw=.4)
        ax.set_xticks(e["dia"]); ax.set_title(tit); ax.set_xlabel("Días respecto al incendio")
    axes[0].set_ylabel("Anomalía PM$_{2.5}$ (µg/m³)")
    h, l = axes[0].get_legend_handles_labels()
    fig.tight_layout(w_pad=1, rect=(0, 0, 1, .9))
    fig.legend(h, l, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(.5, 1.0))
    fig.savefig(FIGS / "fig3_eventos.pdf"); plt.close(fig)


# ── Fig. 4: coeficientes SARIMAX por rezago ─────────────────────────────────
def fig_coef():
    d = pd.read_csv(TABLAS / "fase2_inferencia_sarimax.csv")
    d = d[d["fuente"] == "ciudad"]
    fig, ax = plt.subplots(figsize=(COL, 2.2))
    for i, (_, r) in enumerate(d.iterrows()):
        b = np.array([r[f"b_l{k}"] for k in range(4)]); p = np.array([r[f"p_l{k}"] for k in range(4)])
        se = np.abs(b) / np.maximum(norm.isf(p / 2), 1e-3)
        ax.errorbar(np.arange(4) + (i - 2) * .12, b, yerr=1.96 * se, fmt="o", ms=3, capsize=1.5, lw=.8,
                    color=COLORES[r["estacion"]], label=NOMBRE[r["estacion"]])
    ax.axhline(0, color="k", lw=.5)
    ax.set_xticks(range(4)); ax.set_xticklabels(["$t$", "$t-1$", "$t-2$", "$t-3$"])
    ax.set_xlabel("Rezago del incendio"); ax.set_ylabel(r"$\beta_k$ (µg/m³ por log(1+ha))")
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.0), frameon=False, columnspacing=.8, handletextpad=.2)
    fig.savefig(FIGS / "fig4_coeficientes.pdf"); plt.close(fig)


# ── Fig. 5: marcador de quema de biomasa (BBP) ──────────────────────────────
def fig_bbp():
    e = pd.read_csv(TABLAS / "bbp_eventos.csv")
    fig, ax = plt.subplots(figsize=(COL, 1.8))
    ax.fill_between(e["dia"], e["placebo_2.5"], e["placebo_97.5"], color="0.82", lw=0, label="Banda placebo 95 %")
    ax.plot(e["dia"], e["anom_bbp"], "o-", color="#8c510a", label="Eventos a ≤10 km")
    ax.axvline(0, color="k", ls=":", lw=.8); ax.axhline(0, color="k", lw=.4)
    ax.set_xticks(e["dia"]); ax.set_xlabel("Días respecto al incendio"); ax.set_ylabel("Anomalía BBP (%)")
    ax.legend(loc="upper right", frameon=False)
    fig.savefig(FIGS / "fig5_bbp.pdf"); plt.close(fig)


if __name__ == "__main__":
    for f in (fig_mapa, fig_serie, fig_eventos, fig_coef, fig_bbp):
        f(); print("ok", f.__name__)
    print("Figuras en", FIGS)

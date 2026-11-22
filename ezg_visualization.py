"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import numpy as np
import plotly.graph_objects as go

import ezg_basins as G
import ezg_constants as C
import ezg_scenario as S


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=340):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=-0.25), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def _farbe(optima, endpunkt) -> list:
    nummer = {int(o): i for i, o in enumerate(optima)}
    return [C.GEBIET_FARBEN[nummer[int(e)] % len(C.GEBIET_FARBEN)] for e in endpunkt]


def build_zustaende(namen, werte, a: dict, weg: list, wertname: str):
    """Ein Balken je Zustand, Farbe = Einzugsgebiet (steilster Abstieg); die Zustände des gewählten Abstiegs haben einen dunklen Rand, lokale Optima ein Sternchen."""
    farben = _farbe(a["optima"], a["endpunkt"])
    rand = [3 if i in weg else 0 for i in range(len(namen))]
    text = ["★" if i in set(int(o) for o in a["optima"]) else "" for i in range(len(namen))]
    fig = go.Figure(go.Bar(x=list(namen), y=[float(w) for w in werte], marker=dict(color=farben, line=dict(color="#222222", width=rand)), text=text, textposition="outside",
                           hovertemplate="Zustand %{x}: %{y}<extra></extra>"))
    fig.update_xaxes(title_text="Zustand", type="category")
    fig.update_yaxes(title_text=wertname)
    return _base(fig)


# Ecken des Würfels in der Zeichenebene: Bit 0 nach rechts, Bit 1 nach oben, Bit 2 schräg nach hinten
_ECKE = {s: (float((s & 1) + 0.45 * ((s >> 2) & 1)), float(((s >> 1) & 1) + 0.35 * ((s >> 2) & 1))) for s in range(8)}


def build_wuerfel(werte, a: dict, weg: list):
    """Der Würfel des Handbeispiels: Ecken = Zustände, Kanten = Nachbarn, Pfeile = steilster Anstieg, Farbe = Einzugsgebiet."""
    fig = go.Figure()
    for s in range(8):
        for b in range(3):
            t = s ^ (1 << b)
            if s < t:
                fig.add_trace(go.Scatter(x=[_ECKE[s][0], _ECKE[t][0]], y=[_ECKE[s][1], _ECKE[t][1]], mode="lines", line=dict(color="rgba(150,150,150,0.5)", width=1),
                                         hoverinfo="skip", showlegend=False))
    farben = _farbe(a["optima"], a["endpunkt"])
    fig.add_trace(go.Scatter(
        x=[_ECKE[s][0] for s in range(8)], y=[_ECKE[s][1] for s in range(8)], mode="markers", showlegend=False,
        marker=dict(size=[34 if s in weg else 26 for s in range(8)], color=farben, line=dict(color="#222222", width=[3 if s in weg else 0 for s in range(8)])),
        hovertemplate=[f"Zustand {s}: Fitness {int(werte[s])}<extra></extra>" for s in range(8)],
    ))
    for s in range(8):
        fig.add_annotation(x=_ECKE[s][0], y=_ECKE[s][1], text=f"<b>{s}</b>|{int(werte[s])}", showarrow=False, font=dict(color="white", size=11))
        z = int(a["zeiger"][s])
        if z != s:
            fig.add_annotation(x=_ECKE[s][0] + 0.78 * (_ECKE[z][0] - _ECKE[s][0]), y=_ECKE[s][1] + 0.78 * (_ECKE[z][1] - _ECKE[s][1]),
                               ax=_ECKE[s][0] + 0.22 * (_ECKE[z][0] - _ECKE[s][0]), ay=_ECKE[s][1] + 0.22 * (_ECKE[z][1] - _ECKE[s][1]),
                               xref="x", yref="y", axref="x", ayref="y", showarrow=True, arrowhead=3, arrowwidth=2, arrowcolor="#222222", text="")
    fig.update_xaxes(visible=False, range=[-0.3, 1.75])
    fig.update_yaxes(visible=False, range=[-0.3, 1.65])
    return _base(fig, height=360)


def build_route_erfolg(zeilen):
    """Erfolg je Instanz, nach Familie gefärbt."""
    fig = go.Figure()
    for familie in S.FAMILIEN:
        teil = [z for z in zeilen if z["familie"] == familie]
        if teil:
            fig.add_trace(go.Scatter(x=[z["idx"] for z in teil], y=[z["erfolg"] for z in teil], mode="markers", marker=dict(color=C.FAMILIEN_FARBEN[familie], size=9),
                                     name=S.FAMILIEN_TEXT[familie], customdata=[z["optima"] for z in teil],
                                     hovertemplate="Instanz %{x}: Erfolg %{y:.3f}, %{customdata} Optima<extra></extra>"))
    fig.update_xaxes(title_text="laufende Nummer der Instanz")
    fig.update_yaxes(title_text="Erfolg (Anteil der Starts)", range=[0, 1.05])
    return _base(fig)


def build_optima_haeufigkeit(zeilen):
    """Wie viele Instanzen haben 1, 2, 3 … lokale Optima?"""
    zahlen = sorted({z["optima"] for z in zeilen})
    fig = go.Figure(go.Bar(x=[str(o) for o in zahlen], y=[sum(z["optima"] == o for z in zeilen) for o in zahlen], marker_color=C.COLOR_SECOND,
                           hovertemplate="%{x} Optima: %{y} Instanzen<extra></extra>"))
    fig.update_xaxes(title_text="Zahl der lokalen Optima", type="category")
    fig.update_yaxes(title_text="Instanzen")
    return _base(fig)


def build_verlauf(verlauf):
    """Verschiedene Endpunkte gegen die Zahl der Abstiege; die Diagonale wäre „jeder Abstieg endet woanders“ (Sättigung)."""
    xs = list(range(1, len(verlauf) + 1))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=xs, mode="lines", line=dict(color=C.COLOR_GREY, dash="dot"), name="jeder Abstieg endet woanders", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=xs, y=list(verlauf), mode="lines", line=dict(color=C.COLOR_LINE, width=3), name="verschiedene Endpunkte",
                             hovertemplate="%{x} Abstiege: %{y} Endpunkte<extra></extra>"))
    fig.update_xaxes(title_text="Zahl der Abstiege")
    fig.update_yaxes(title_text="verschiedene Endpunkte")
    return _base(fig)


def build_erfolg_gegen_n(m: dict):
    """Eingefrorene Messung: Erfolg gegen n, aufgezählt (Mittel über alle Familien) und Stichproben je Familie (Messreihe A)."""
    fig = go.Figure()
    route = m["route"]["reihen"]["A"]
    fig.add_trace(go.Scatter(x=[z["n"] for z in route], y=[z["erfolg_mittel"] for z in route], mode="lines+markers", line=dict(color="#222222", width=3),
                             name="aufgezählt, alle Familien", hovertemplate="n = %{x}: %{y:.3f}<extra></extra>"))
    for familie in S.FAMILIEN:
        teil = [z for z in m["route_stichprobe"]["reihen"]["A"] if z["familie"] == familie]
        fig.add_trace(go.Scatter(x=[z["n"] for z in teil], y=[z["erfolg_mittel"] for z in teil], mode="lines+markers", line=dict(color=C.FAMILIEN_FARBEN[familie], dash="dot"),
                                 name=f"Stichprobe, {S.FAMILIEN_TEXT[familie]}", hovertemplate="n = %{x}: %{y:.3f}<extra></extra>"))
    fig.update_xaxes(title_text="Städte n")
    fig.update_yaxes(title_text="Erfolg (Mittel über Instanzen)", range=[0, 1.05])
    return _base(fig, height=380)


def build_rang(groessen, zustaende: int):
    """Rang-Größe-Kurve der Einzugsgebiete, beide Achsen logarithmisch."""
    g = np.sort(np.asarray(groessen))[::-1] / float(zustaende)
    fig = go.Figure(go.Scatter(x=list(range(1, len(g) + 1)), y=g.tolist(), mode="lines+markers", marker=dict(size=4), line=dict(color=C.COLOR_LINE),
                               hovertemplate="Rang %{x}: Anteil %{y:.5f}<extra></extra>"))
    fig.update_xaxes(title_text="Rang des Einzugsgebiets (1 = größtes)", type="log")
    fig.update_yaxes(title_text="Anteil der Starts", type="log")
    return _base(fig)


def build_hoehe(hoehen, groessen, zustaende: int):
    """Höhe des Gipfels gegen die Größe seines Einzugsgebiets."""
    fig = go.Figure(go.Scatter(x=[float(h) for h in hoehen], y=(np.asarray(groessen) / float(zustaende)).tolist(), mode="markers", marker=dict(color=C.COLOR_SECOND, size=5, opacity=0.6),
                               hovertemplate="Fitness %{x:.4f}: Anteil %{y:.5f}<extra></extra>"))
    fig.update_xaxes(title_text="Fitness des lokalen Optimums")
    fig.update_yaxes(title_text="Anteil der Starts im Einzugsgebiet", type="log")
    return _base(fig)


def build_optima_instanzen(zeilen, erwartung=None):
    """Zahl der lokalen Optima je Landschaft gleichen K."""
    fig = go.Figure(go.Scatter(x=[z["idx"] for z in zeilen], y=[z["optima"] for z in zeilen], mode="markers", marker=dict(color=C.COLOR_LINE, size=9), name="je Landschaft",
                               hovertemplate="Landschaft %{x}: %{y} Optima<extra></extra>"))
    if erwartung is not None:
        xs = [min(z["idx"] for z in zeilen) - 0.5, max(z["idx"] for z in zeilen) + 0.5]
        fig.add_trace(go.Scatter(x=xs, y=[erwartung, erwartung], mode="lines", line=dict(color=C.COLOR_THIRD, dash="dash"), name="Erwartung 2^N/(N+1)", hoverinfo="skip"))
    fig.update_xaxes(title_text="Zufalls-Seed der Landschaft")
    fig.update_yaxes(title_text="lokale Optima", rangemode="tozero")
    return _base(fig)


def build_gefunden(groessen, st: dict):
    """Erwartete Zahl gefundener Optima gegen die Zahl der Abstiege (exakt), dazu die Stichprobe und Chao 1."""
    wahr = len(groessen)
    ks = [10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ks, y=[wahr] * len(ks), mode="lines", line=dict(color="#222222", dash="dash"), name="wahre Zahl (aufgezählt)", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=ks, y=[G.erwartete_verschiedene(groessen, k) for k in ks], mode="lines", line=dict(color=C.COLOR_LINE, width=3), name="gefunden, exakte Erwartung",
                             hovertemplate="%{x} Abstiege: %{y:.1f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[st["k"]], y=[st["gefunden_mittel"]], mode="markers", marker=dict(color=C.COLOR_SECOND, size=11), name="gefunden, Mittel der Stichproben",
                             error_y=dict(type="data", symmetric=False, array=[st["gefunden_max"] - st["gefunden_mittel"]], arrayminus=[st["gefunden_mittel"] - st["gefunden_min"]]),
                             hovertemplate="%{y:.1f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[st["k"]], y=[st["chao_mittel"]], mode="markers", marker=dict(color=C.COLOR_THIRD, size=11, symbol="diamond"), name="Chao 1, Mittel der Stichproben",
                             error_y=dict(type="data", symmetric=False, array=[st["chao_max"] - st["chao_mittel"]], arrayminus=[st["chao_mittel"] - st["chao_min"]]),
                             hovertemplate="%{y:.1f}<extra></extra>"))
    fig.update_xaxes(title_text="Zahl der Abstiege k", type="log")
    fig.update_yaxes(title_text="Zahl der Optima", rangemode="tozero")
    return _base(fig, height=380)


def build_regel(zeilen):
    """Erfolg je Instanz: steilster Abstieg gegen zufällig verbessernd; auf der Diagonale sind beide gleich."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(color=C.COLOR_GREY, dash="dot"), name="beide Regeln gleich", hoverinfo="skip"))
    for familie in S.FAMILIEN:
        teil = [z for z in zeilen if z["familie"] == familie]
        if teil:
            fig.add_trace(go.Scatter(x=[z["erfolg"] for z in teil], y=[z["erfolg_zufall"] for z in teil], mode="markers", marker=dict(color=C.FAMILIEN_FARBEN[familie], size=9),
                                     name=S.FAMILIEN_TEXT[familie], hovertemplate="steilster %{x:.3f}, zufällig verbessernd %{y:.3f}<extra></extra>"))
    fig.update_xaxes(title_text="Erfolg, steilster Abstieg", range=[0, 1.05])
    fig.update_yaxes(title_text="Erfolg, zufällig verbessernd", range=[0, 1.05])
    return _base(fig, height=380)

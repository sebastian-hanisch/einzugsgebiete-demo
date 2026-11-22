"""App-Tests mit Inhalt: je Preset die erwartete Verdikt-Zeile (kein Preset ohne Wirkung meldet eine Wirkung), Expander per Titel, Regler."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import ezg_constants as C
import ezg_evaluation as ev

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(preset=None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    at.run()
    if preset is not None:
        at.sidebar.button(key=f"preset_{preset}").click().run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _texte(at) -> dict:
    return {kind: [e.value for e in getattr(at, kind)] for kind in ("success", "info", "warning", "error")}


def _einer(texte: dict, kind: str, teil: str) -> str:
    treffer = [t for t in texte[kind] if teil in t]
    assert len(treffer) == 1, (kind, teil, texte)
    return treffer[0]


# je Preset: (Art, Textteil) der Verdikte, die genau einmal vorkommen müssen
ERWARTET = {
    "Würfel von Hand (Voreinstellung)": [
        ("info", "2 lokale Optima mit Gebieten von 5 und 3 Starts"), ("info", "Erfolg des steilsten Anstiegs **0,625**"),
        ("info", "Würfel von Hand: Erfolg p = 0,625 (steilster Abstieg). Mindestens ein Treffer in 1, 2 und 3 unabhängigen Zufallsstarts: 0,625, 0,859, 0,947"),
        ("info", "3 Zufallsstarts finden erwartet 1,70 der 2 Optima"), ("info", "n = 7, 40 Instanzen aus 4 Familien, alle 360 Touren als Start"),
        ("info", "n = 20, gleichverteilt, eine Instanz, 200 steilste Abstiege"), ("info", "N = 12, K = 2, diese Landschaft"),
    ],
    "Rundtour n = 5": [("info", "2 lokale Optima mit Gebieten von 10 und 2 Starts"), ("info", "Erfolg des steilsten Abstiegs **0,833**"), ("info", "Erfolg p = 0,833")],
    "Rundtour n = 5, ein Optimum": [("success", "**ein** lokales Optimum"), ("success", "der Erfolg ist **1** bei beiden Regeln"), ("info", "Erfolg p = 1,000")],
    "Rundtour n = 8": [("info", "n = 8, 40 Instanzen aus 4 Familien, alle 2520 Touren als Start"), ("info", "dieselbe Zahl (0,6500)")],
    "Rundtour n = 9": [("info", "n = 9, 40 Instanzen aus 4 Familien, alle 20160 Touren als Start"), ("info", "dieselbe Zahl (0,7037)")],
    "NK, K = 4": [("info", "N = 16, K = 4, diese Landschaft"), ("warning", "100 Abstiege von Zufallsstarts, 100 Wiederholungen")],
    "NK, K = 8": [("info", "N = 16, K = 8, diese Landschaft"), ("warning", "100 Abstiege von Zufallsstarts, 100 Wiederholungen")],
    "Stichprobe n = 30": [("info", "n = 30, gleichverteilt, eine Instanz, 200 steilste Abstiege")],
}


def test_erwartungen_decken_jedes_preset():
    assert set(ERWARTET) == set(C.PRESETS)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_preset_zeigt_die_erwarteten_verdikte_und_keinen_fehler(name):
    texte = _texte(_app(name))
    assert not texte["error"]
    for kind, teil in ERWARTET[name]:
        _einer(texte, kind, teil)


def test_preset_ein_optimum_meldet_nur_ein_optimum_und_erfolg_eins():
    at = _app("Rundtour n = 5, ein Optimum")
    werte = {m.label: m.value for m in at.metric}
    assert werte["Lokale Optima"] == "1" and werte["Erfolg, steilster Abstieg"] == "1,000" and werte["Erfolg, zufällig verbessernd"] == "1,000"
    assert not any("dieselben Optima, andere Gebiete" in t for kind in ("info", "success") for t in _texte(at)[kind])     # kein Regel-Effekt bei einem Optimum


def test_kennzahlen_des_wuerfels_und_auswertungen_des_gewaehlten_abstiegs():
    at = _app()
    werte = {m.label: m.value for m in at.metric}
    assert werte["Lokale Optima"] == "2" and werte["Erfolg, steilster Abstieg"] == "0,625" and werte["Erfolg, zufällig verbessernd"] == "0,500"
    assert werte["Auswertungen dieses Abstiegs"] == "10"                   # Start 0: 0 → 4 → 6: 1 für den Start, dann drei mal drei Nachbarn
    at.sidebar.slider(key="start_slider").set_value(3).run()
    assert {m.label: m.value for m in at.metric}["Auswertungen dieses Abstiegs"] == "4"       # Start im Optimum: 1 für den Start, einmal alle drei Nachbarn


def test_regel_umschalter_aendert_das_verdikt_von_experiment_1():
    at = _app()
    assert any("Zum Vergleich die Regel „zufällig verbessernd“: Erfolg 0,500." in t for t in _texte(at)["info"])
    at.sidebar.radio(key="regel_radio").set_value(C.REGELN[1]).run()
    assert not at.exception
    _einer(_texte(at), "info", "erreicht dieser Start das Beste mit Wahrscheinlichkeit 0,500")       # Start 0 des Würfels: 1/2


def test_stichprobengroesse_k_wirkt_auf_experiment_5():
    at = _app()
    alle = _texte(at)["info"] + _texte(at)["warning"]
    assert sum("100 Abstiege von Zufallsstarts, 100 Wiederholungen" in t for t in alle) == 1
    at.sidebar.select_slider(key="sk_select").set_value(10000).run()
    assert not at.exception
    alle = _texte(at)["info"] + _texte(at)["warning"]
    assert sum("10000 Abstiege von Zufallsstarts, 100 Wiederholungen" in t for t in alle) == 1
    assert not any(t.startswith("100 Abstiege von Zufallsstarts") for t in alle)


def test_expander_per_titel_und_eingefrorene_tabellen():
    at = _app()
    titel = [e.label for e in at.expander]
    for t in ("So funktionieren Abstieg und Einzugsgebiet", "Erklärung: die zwei Abstiegsregeln", "🔬 Experiment 6: Die Regel ändert die Gebiete", "📐 Mathematische Formulierung"):
        assert t in titel
    assert titel[-1] == "📐 Mathematische Formulierung"
    assert sum(t.startswith("Eingefrorene Messung") for t in titel) == 4
    alles = " ".join(m.value for m in at.markdown)
    m = ev.lade_messung()
    for tabelle in (ev.tabelle_route(m), ev.tabelle_route_stichprobe(m), ev.tabelle_nk(m), ev.tabelle_nk_gefunden(m), ev.tabelle_chao(m), ev.tabelle_route_regel(m), ev.tabelle_nk_regel(m)):
        assert tabelle in alles
    assert "🚧 Wo die Annahmen enden" in [s.value for s in at.subheader]
    assert sum(s.value.startswith("🔬 Experiment") for s in at.subheader) == 4          # Experiment 1 ist die Primäransicht, Experiment 6 steht im Expander
    assert 1 + sum(s.value.startswith("🔬 Experiment") for s in at.subheader) == 5      # höchstens fünf Experimente auf der Seite


def test_experiment_6_zeigt_beide_regeln_fuer_die_instanzen_von_experiment_2():
    at = _app()
    text = _einer(_texte(at), "info", "Erfolg steilster Abstieg im Mittel")
    assert text.startswith("n = 7, 40 Instanzen:") and "schlechter" in text and "gleich" in text and "besser" in text


def test_raender_laufen():
    at = _app()
    at.sidebar.slider(key="n_slider").set_value(C.N_MIN).run()
    assert not at.exception and at.sidebar.slider(key="k_slider").value <= C.N_MIN - 1
    at.sidebar.slider(key="k_slider").set_value(0).run()                                 # K = 0: ein Optimum
    assert not at.exception
    _einer(_texte(at), "success", "nur ein Optimum")
    at.sidebar.slider(key="rn_slider").set_value(5).run()
    at.sidebar.slider(key="rinst_slider").set_value(C.RINST_MIN).run()
    at.sidebar.select_slider(key="sn_select").set_value(12).run()
    at.sidebar.select_slider(key="sab_select").set_value(100).run()
    assert not at.exception and not _texte(at)["error"]

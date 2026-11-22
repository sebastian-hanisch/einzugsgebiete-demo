"""Die eingefrorene Messung in Teilen neu gerechnet: Zählungen exakt, Gleitkomma mit relativer Toleranz 1e-9, Stichproben als Band.

Der volle Vergleich läuft mit `python tools/ezg_make_messung.py --check` (mehrere Minuten, nicht in der Suite)."""

import importlib.util
from pathlib import Path

import pytest

import ezg_constants as C
import ezg_evaluation as ev
import ezg_scenario as S

ROOT = Path(__file__).resolve().parent.parent
M = ev.lade_messung()
ZAEHLUNGEN = ("instanzen", "familien", "touren", "nachbarn", "optima_max", "ein_optimum", "erfolg_unter_halb", "groesstes_ist_global", "schritte_max",
              "gleichstand_instanzen", "zufall_schlechter", "zufall_besser", "zufall_gleich")


def _werkzeug():
    spec = importlib.util.spec_from_file_location("ezg_make_messung", ROOT / "tools" / "ezg_make_messung.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def test_aufbau_der_messung():
    assert set(M) >= {"hinweis", "skript", "route", "route_stichprobe", "nk", "chao"}
    for reihe in ("A", "B"):
        assert [(z["n"], z["instanzen"]) for z in M["route"]["reihen"][reihe]] == [(7, 120), (8, 120), (9, 120), (10, 40)]
        assert [(z["n"], z["familie"]) for z in M["route_stichprobe"]["reihen"][reihe]] == [(n, f) for n in (12, 13, 30, 50) for f in S.FAMILIEN]
        assert [z["k"] for z in M["nk"]["reihen"][reihe]] == [1, 2, 4, 8, 15]
        assert [(z["k"], z["abstiege"]) for z in M["chao"]["reihen"][reihe]] == [(4, 100), (4, 1000), (8, 100), (8, 1000)]
    assert M["nk"]["n"] == 16 and M["nk"]["instanzen"] == 30 and M["route"]["familien"] == list(S.FAMILIEN)


@pytest.mark.parametrize("reihe, start", [("A", 0), ("B", 1000)])
@pytest.mark.parametrize("n", [7, 8])
def test_route_neu_gerechnet(reihe, start, n):
    alt = next(z for z in M["route"]["reihen"][reihe] if z["n"] == n)
    r = ev.route_viele(n, 30, start)
    for feld in ZAEHLUNGEN:
        assert r[feld] == alt[feld], feld
    for feld in ("optima_mittel", "erfolg_mittel", "erfolg_min", "erfolg_max", "schritte_mittel", "kosten_abstieg", "zufall_mittel", "diff_mittel", "diff_min", "diff_max", "rho1"):
        assert r[feld] == pytest.approx(alt[feld], rel=1e-9, abs=1e-12), feld
    for familie in S.FAMILIEN:
        mittel = sum(z["erfolg"] for z in r["zeilen"] if z["familie"] == familie) / 30
        assert mittel == pytest.approx(alt["je_familie"][familie], rel=1e-9)


def test_nk_k4_neu_gerechnet():
    alt = next(z for z in M["nk"]["reihen"]["A"] if z["k"] == 4)
    v = ev.nk_viele(16, 4, 0, 30, mit_regel=True)
    for feld in ("instanzen", "zustaende", "optima_min", "optima_max", "spearman_zahl", "zufall_schlechter", "zufall_besser", "zufall_gleich", "ks"):
        assert v[feld] == alt[feld], feld
    for feld in ("optima_mittel", "erfolg_mittel", "erfolg_min", "erfolg_max", "groesstes_mittel", "effektiv_mittel", "top10_mittel", "spearman_mittel", "kosten_abstieg",
                 "zufall_mittel", "diff_mittel", "erwartung_voll"):
        assert v[feld] == pytest.approx(alt[feld], rel=1e-9, abs=1e-12), feld
    assert v["gefunden_mittel"] == pytest.approx(alt["gefunden_mittel"], rel=1e-9)


def test_die_zwei_messreihen_sind_verschiedene_instanzen():
    a, b = (M["nk"]["reihen"][r][2] for r in ("A", "B"))                # K = 4
    assert a["optima_mittel"] != b["optima_mittel"] and a["erfolg_mittel"] != b["erfolg_mittel"]


def test_stichprobe_n12_neu_gerechnet():
    """Eine Zelle (n = 12, gleichverteilt, Messreihe A): Referenz Bellman-Held-Karp, dieselben Zufalls-Seeds; Treffer und Endpunkte sind Zählungen."""
    alt = next(z for z in M["route_stichprobe"]["reihen"]["A"] if z["n"] == 12 and z["familie"] == "gleich")
    stich = [ev.stichprobe_route(12, "gleich", i, 2000, S.held_karp(S.route_abstaende("gleich", 12, i))) for i in range(5)]
    assert sum(s["erfolg"] for s in stich) / 5 == pytest.approx(alt["erfolg_mittel"], abs=2 / 2000)     # Band: ein Treffer mehr oder weniger je Instanz bei Rundungsgleichstand
    assert sum(s["verschiedene"] for s in stich) / 5 == pytest.approx(alt["verschiedene_mittel"], abs=0.5)
    assert sum(s["kosten_abstieg"] for s in stich) / 5 == pytest.approx(alt["kosten_abstieg"], rel=1e-3)
    assert sum(abs(s["beste"] - s["referenz"]) <= 1e-9 * s["referenz"] for s in stich) == alt["beste_gleich_referenz"] == 5


def test_chao_k4_neu_gerechnet_und_mit_fremden_seeds_im_band():
    alt = next(z for z in M["chao"]["reihen"]["A"] if z["k"] == 4 and z["abstiege"] == 100)
    landschaften = [ev.nk_eine(16, 4, i) for i in range(20)]
    st = [ev.stichprobe_nk(a["endpunkt"], 100, C.WIEDERHOLUNGEN, i) for i, a in enumerate(landschaften)]
    verh = [s["chao_mittel"] / a["zahl_optima"] for s, a in zip(st, landschaften)]
    assert sum(a["zahl_optima"] for a in landschaften) / 20 == alt["wahr_mittel"]
    assert sum(s["gefunden_mittel"] for s in st) / 20 == pytest.approx(alt["gefunden_mittel"], rel=1e-9)
    assert min(verh) == pytest.approx(alt["verh_min"], rel=1e-9) and max(verh) == pytest.approx(alt["verh_max"], rel=1e-9)
    fremd = [ev.stichprobe_nk(a["endpunkt"], 100, C.WIEDERHOLUNGEN, 7000 + i)["chao_mittel"] / a["zahl_optima"] for i, a in enumerate(landschaften)]
    assert sum(fremd) / 20 == pytest.approx(alt["verh_mittel"], abs=0.03) and max(fremd) < 1


def test_vergleich_des_werkzeugs_erkennt_abweichungen():
    w = _werkzeug()
    a = {"x": [1.0, {"y": 2}], "z": "t"}
    assert w.gleich(a, {"x": [1.0 + 1e-12, {"y": 2}], "z": "t"}) == []
    assert len(w.gleich(a, {"x": [1.001, {"y": 2}], "z": "t"})) == 1 and len(w.gleich(a, {"x": [1.0, {"y": 3}], "z": "t"})) == 1
    assert len(w.gleich(a, {"x": [1.0], "z": "t"})) == 1 and len(w.gleich(a, {"x": [1.0, {"y": 2}]})) == 1
    assert w.STAND == M["nk"]["stand"] and set(w.TEILE) <= set(M)

"""Eigenschaften und Randfälle der Einzugsgebiete (feste Zufalls-Seeds)."""

import numpy as np
import pytest

import ezg_basins as G
import ezg_evaluation as ev
import ezg_route as RT
import ezg_scenario as S

FAELLE = [(f, n, i) for f in S.FAMILIEN for n in (6, 7) for i in range(3)]              # 24 Rundtour-Instanzen
NK_FAELLE = [(8, k, i) for k in (0, 1, 3, 7) for i in range(5)]                         # 20 NK-Landschaften


@pytest.mark.parametrize("familie, n, idx", FAELLE)
def test_skalieren_und_verschieben_aendert_die_gebiete_nicht(familie, n, idx):
    kosten, tabelle = S.route_landschaft(familie, n, idx)
    a = ev.analyse(kosten, tabelle, True)
    for neu in (kosten * 3.5, kosten + 1000.0):
        b = ev.analyse(neu, tabelle, True)
        assert b["endpunkt"].tolist() == a["endpunkt"].tolist() and b["erfolg"] == a["erfolg"]
        assert b["erfolg_zufall"] == pytest.approx(a["erfolg_zufall"], abs=1e-12)


@pytest.mark.parametrize("familie, n, idx", FAELLE[:12])
def test_umbenennen_der_staedte_aendert_groessen_und_zahl_der_optima_nicht(familie, n, idx):
    d = np.array(S.route_abstaende(familie, n, idx))
    perm = list(range(n))[::-1]
    perm[0], perm[2] = perm[2], perm[0]
    touren, tabelle = RT.alle_touren(n), RT.nachbar_tabelle(n, "2-opt")
    a = ev.analyse(RT.tourlaengen(d, touren), tabelle, True)
    b = ev.analyse(RT.tourlaengen(d[np.ix_(perm, perm)], touren), tabelle, True)
    assert sorted(a["groessen"].tolist()) == sorted(b["groessen"].tolist())
    assert a["erfolg"] == pytest.approx(b["erfolg"]) and a["erfolg_zufall"] == pytest.approx(b["erfolg_zufall"], abs=1e-12)


@pytest.mark.parametrize("n, k, idx", NK_FAELLE)
def test_spiegeln_des_bitraums_bildet_gebiete_auf_gebiete_gleicher_groesse_ab(n, k, idx):
    kosten, tabelle, _ = S.nk_landschaft(n, k, idx)
    a = ev.analyse(kosten, tabelle)
    b = ev.analyse(kosten[::-1].copy(), tabelle)                     # Zustand s wird zu 2^n - 1 - s
    assert sorted(a["groessen"].tolist()) == sorted(b["groessen"].tolist())
    assert b["optima"].tolist() == sorted((len(kosten) - 1 - a["optima"]).tolist())
    assert a["erfolg"] == b["erfolg"]


@pytest.mark.parametrize("familie, n, idx", FAELLE)
def test_erfolg_liegt_in_den_grenzen_und_ist_eins_genau_bei_einem_optimum(familie, n, idx):
    kosten, tabelle = S.route_landschaft(familie, n, idx)
    a = ev.analyse(kosten, tabelle, True)
    assert 1 / len(kosten) <= a["erfolg"] <= 1 and 1 / len(kosten) <= a["erfolg_zufall"] <= 1
    assert (a["erfolg"] == 1.0) == (a["zahl_optima"] == 1)
    if a["zahl_optima"] == 1:
        assert a["erfolg_zufall"] == 1.0 and a["effektiv"] == pytest.approx(1.0)
    assert 1.0 - 1e-12 <= a["effektiv"] <= a["zahl_optima"] + 1e-12
    assert np.all((a["p_zufall"] >= 0) & (a["p_zufall"] <= 1))
    assert a["kosten_abstieg"] == pytest.approx(1 + (a["schritte_mittel"] + 1) * a["nachbarn"])
    assert a["gleichstaende"] == 0                                    # in diesen Instanzen entscheidet nie die Reihenfolge der Nachbarn


@pytest.mark.parametrize("n, k, idx", NK_FAELLE)
def test_wahrscheinlichkeiten_je_optimum_summieren_sich_zu_eins(n, k, idx):
    """Zufällig verbessernd: je Start ist die Summe der Wahrscheinlichkeiten über alle Optima 1 (jedes Optimum einmal als Ziel gerechnet)."""
    kosten, tabelle, _ = S.nk_landschaft(n, k, idx)
    a = ev.analyse(kosten, tabelle)
    summe = np.zeros(len(kosten))
    for o in a["optima"].tolist():
        ziel = kosten.copy()
        ziel[o] = kosten.min() - 1.0                                  # dieses Optimum zum einzigen globalen machen; die Ordnung der Nachbarn bleibt
        summe += G.treffer_zufaellig(ziel, tabelle)
    assert summe.tolist() == pytest.approx([1.0] * len(kosten), abs=1e-9)


@pytest.mark.parametrize("n, k, idx", NK_FAELLE)
def test_erwartete_verschiedene_wachsen_mit_k_und_bleiben_unter_der_zahl_der_optima(n, k, idx):
    a = ev.nk_eine(n, k, idx)
    werte = [G.erwartete_verschiedene(a["groessen"], kk) for kk in (1, 2, 10, 100, 1000, 100000)]
    assert werte[0] == pytest.approx(1.0) and all(x <= y + 1e-12 for x, y in zip(werte, werte[1:])) and werte[-1] <= a["zahl_optima"] + 1e-9
    deckung = [G.erwartete_deckung(a["groessen"], kk) for kk in (1, 10, 1000)]
    assert all(0 < x <= y + 1e-12 <= 1 + 1e-9 for x, y in zip(deckung, deckung[1:]))
    assert deckung[0] == pytest.approx(1 / a["effektiv"])            # ein Start: Summe p² = 1 / effektive Zahl
    assert [G.mindestens_ein_treffer(a["erfolg"], kk) for kk in (0, 1)] == pytest.approx([0.0, a["erfolg"]])


def test_k0_hat_ein_einzugsgebiet_und_erfolg_eins():
    for n in (1, 2, 5, 10):
        a = ev.nk_eine(n, 0, 3)
        assert a["zahl_optima"] == 1 and a["erfolg"] == 1.0 and a["top10"] == 1.0 and a["spearman"] is None
        assert a["schritte_max"] <= n                                 # höchstens jedes Gen einmal wechseln


# ------------------------------------------------------------------------------------------------------------------ Randfälle


def test_konstante_landschaft_jeder_zustand_ist_optimum():
    kosten, tabelle = np.zeros(8), G.nk_tabelle(3)
    a = ev.analyse(kosten, tabelle, True)
    assert a["zahl_optima"] == 8 and a["erfolg"] == 1.0 and a["schritte_max"] == 0     # alle Zustände sind (schwache) globale Optima
    assert a["erfolg_zufall"] == 1.0 and a["effektiv"] == pytest.approx(8.0) and a["gleichstaende"] == 8


def test_genau_zwei_optima():
    # Kette 0-1-2-3 als Ring mit vier Zuständen (N = 2): Kosten 0, 1, 1.5, 0.5 → Optima 0 und 3? Nachbarn von s: s^1, s^2.
    kosten = np.array([0.0, 2.0, 3.0, 1.0])                           # 0: Nachbarn 1 (2), 2 (3) → Optimum; 3: Nachbarn 2 (3), 1 (2) → Optimum
    a = ev.analyse(kosten, G.nk_tabelle(2), True)
    assert a["optima"].tolist() == [0, 3] and a["endpunkt"].tolist() == [0, 0, 0, 3]   # 1 → 0 (0 < 1), 2 → 0 (bester Nachbar ist 0)
    assert a["erfolg"] == 0.75 and a["effektiv"] == pytest.approx(1 / (0.75 ** 2 + 0.25 ** 2))
    assert a["p_zufall"].tolist() == [1.0, 0.5, 0.5, 0.0] and a["erfolg_zufall"] == 0.5


def test_gleichstand_der_erste_nachbar_in_fester_reihenfolge():
    kosten = np.array([5.0, 1.0, 1.0, 9.0])                           # Zustand 0: beide Nachbarn (1 und 2) gleich gut → der erste (1)
    a = ev.analyse(kosten, G.nk_tabelle(2))
    assert int(a["zeiger"][0]) == 1 and a["gleichstaende"] >= 1
    assert a["optima"].tolist() == [1, 2] and a["erfolg"] == 1.0      # beide Optima sind global: jeder Start trifft ein bestes


def test_toleranz_an_einem_nahezu_gleich_guten_nachbarn():
    kosten = np.array([1.0, 1.0 - 1e-15, 2.0, 3.0])                   # Zustand 1 ist um 1e-15 besser als 0: innerhalb der Toleranz, kein Schritt
    a = ev.analyse(kosten, G.nk_tabelle(2))
    assert int(a["zeiger"][0]) == 0 and int(a["zeiger"][1]) == 1
    assert bool(G.strikt_besser(1.0 - 1e-9, 1.0)) and not bool(G.strikt_besser(1.0 - 1e-13, 1.0))
    assert bool(G.strikt_besser(5e4 * (1 - 1e-11), 5e4)) and not bool(G.strikt_besser(5e4 * (1 - 1e-13), 5e4))    # relativ bei großen Werten


def test_ein_gen_und_vier_staedte():
    a = ev.analyse(np.array([-0.2, -0.9]), G.nk_tabelle(1), True)      # N = 1: zwei Zustände, Fitness 0,2 und 0,9
    assert a["optima"].tolist() == [1] and a["endpunkt"].tolist() == [1, 1] and a["erfolg"] == 1.0
    d = [[0, 1, 5, 2], [1, 0, 3, 7], [5, 3, 0, 4], [2, 7, 4, 0]]      # n = 4: drei Touren, jede hat die zwei anderen als Nachbarn
    kosten = RT.tourlaengen(d, RT.alle_touren(4))
    a = ev.analyse(kosten, RT.nachbar_tabelle(4, "2-opt"), True)
    assert a["zustaende"] == 3 and a["nachbarn"] == 2 and a["zahl_optima"] == 1 and a["erfolg"] == 1.0 and a["erfolg_zufall"] == 1.0


def test_chao_und_spearman_randfaelle():
    assert G.spearman([1.0], [2.0]) is None and G.spearman([1, 1, 1], [1, 2, 3]) is None
    assert G.spearman([1, 2, 3], [10, 20, 30]) == pytest.approx(1.0) and G.spearman([1, 2, 3], [3, 2, 1]) == pytest.approx(-1.0)
    assert G.gleichstaende(np.array([1.0, 2.0]), G.nk_tabelle(1)) == 0     # ein Nachbar: kein Gleichstand möglich
    assert G.effektive_zahl([4]) == 1.0 and G.effektive_zahl([2, 2]) == pytest.approx(2.0)


def test_stichprobe_route_zaehlt_und_referenz():
    s = ev.stichprobe_route(8, "gleich", 0, 40)
    kosten, tabelle = S.route_landschaft("gleich", 8, 0)
    a = ev.analyse(kosten, tabelle)
    assert s["verschiedene"] <= a["zahl_optima"] and s["verlauf"][-1] == s["verschiedene"] and len(s["verlauf"]) == 40
    assert all(x <= y for x, y in zip(s["verlauf"], s["verlauf"][1:])) and s["verlauf"][0] == 1
    assert s["beste"] >= float(kosten.min()) - 1e-9 and s["treffer"] >= 1 and not s["bewiesen"]
    mit = ev.stichprobe_route(8, "gleich", 0, 40, referenz=float(kosten.min()))
    assert mit["bewiesen"] and mit["treffer"] <= s["treffer"] and mit["erfolg"] == mit["treffer"] / 40
    unerreichbar = ev.stichprobe_route(8, "gleich", 0, 10, referenz=0.5 * float(kosten.min()))
    assert unerreichbar["treffer"] == 0 and unerreichbar["erfolg"] == 0.0

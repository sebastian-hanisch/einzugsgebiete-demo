"""Orakel-Tests einzugsgebiete-demo: jede Kernroutine gegen einen anderen Rechenweg.

* Endpunkte und Schritte (alle Starts rücken gleichzeitig vor) gegen eine ausgeschriebene Abstiegsschleife je Start
* lokale Optima gegen die Prüfung aller Nachbarn je Zustand; Summe der Gebiete = Zahl der Zustände
* „zufällig verbessernd“ gegen die Lösung des linearen Systems (I - Q) P = R und gegen Würfeln (Band von 4 Standardfehlern)
* kürzeste Tour: Aufzählung gegen Bellman-Held-Karp, Bellman-Held-Karp gegen eine Aufzählung aller Permutationen
* steilster Abstieg ohne Aufzählung gegen die aufgezählte Landschaft
* Rangkorrelation gegen scipy, erwartete verschiedene Optima gegen Würfeln, Zahl der Optima bei K = N-1 gegen 2^N/(N+1) (Band)
Die Bruch-Orakel der Handbeispiele stehen in tests/test_handbeispiele.py."""

import itertools
import math

import numpy as np
import pytest

import ezg_basins as G
import ezg_basis as B
import ezg_evaluation as ev
import ezg_nk as NK
import ezg_rng as R
import ezg_route as RT
import ezg_scenario as S

ROUTEN = [("gleich", 6, 0), ("cluster", 7, 1), ("gitter", 7, 2), ("netz", 8, 3), ("gleich", 8, 4)]
NKS = [(4, 0, 1), (6, 2, 2), (8, 3, 3), (8, 7, 4), (10, 4, 5), (10, 9, 6)]


def _landschaften():
    for familie, n, idx in ROUTEN:
        yield (familie, n, idx), S.route_landschaft(familie, n, idx)
    for n, k, idx in NKS:
        kosten, tabelle, _ = S.nk_landschaft(n, k, idx)
        yield (n, k, idx), (kosten, tabelle)


def _schleife(kosten, tabelle, start):
    """Ausgeschriebener steilster Abstieg eines Starts: bester Nachbar in fester Reihenfolge, strikt besser."""
    x, schritte = start, 0
    while True:
        bester, wert = None, kosten[x]
        for y in tabelle[x].tolist():
            if kosten[y] < wert:
                bester, wert = y, kosten[y]
        if bester is None:
            return x, schritte
        x, schritte = bester, schritte + 1


@pytest.mark.parametrize("name, landschaft", list(_landschaften()), ids=lambda v: str(v) if isinstance(v, tuple) and len(v) == 3 else None)
def test_endpunkte_und_schritte_gegen_abstiegsschleife(name, landschaft):
    kosten, tabelle = landschaft
    a = ev.analyse(kosten, tabelle)
    for start in range(len(kosten)):
        assert (int(a["endpunkt"][start]), int(a["schritte"][start])) == _schleife(kosten, tabelle, start)


@pytest.mark.parametrize("name, landschaft", list(_landschaften()), ids=lambda v: str(v) if isinstance(v, tuple) and len(v) == 3 else None)
def test_endpunkte_sind_genau_die_lokalen_optima_und_die_gebiete_teilen_den_raum(name, landschaft):
    kosten, tabelle = landschaft
    a = ev.analyse(kosten, tabelle)
    lokale = [x for x in range(len(kosten)) if all(kosten[y] >= kosten[x] for y in tabelle[x].tolist())]
    assert a["optima"].tolist() == lokale
    assert int(a["groessen"].sum()) == len(kosten) == a["zustaende"]
    assert a["erfolg"] == pytest.approx(sum(int(g) for g, o in zip(a["groessen"], a["optima"]) if kosten[o] == kosten.min()) / len(kosten))


def test_neun_staedte_200_zufallsstarts_gegen_abstiegsschleife():
    kosten, tabelle = S.route_landschaft("gitter", 9, 0)
    a = ev.analyse(kosten, tabelle)
    rng = R.SplitMix64(11)
    for _ in range(200):
        start = rng.below(len(kosten))
        assert (int(a["endpunkt"][start]), int(a["schritte"][start])) == _schleife(kosten, tabelle, start)


def _lineares_system(kosten, tabelle):
    """Absorptionswahrscheinlichkeit ins globale Optimum als Lösung von (I - Q) P = R mit der ausgeschriebenen Übergangsmatrix."""
    m = len(kosten)
    lokal = [all(kosten[y] >= kosten[x] for y in tabelle[x].tolist()) for x in range(m)]
    a = np.eye(m)
    b = np.zeros(m)
    for x in range(m):
        if lokal[x]:
            b[x] = 1.0 if kosten[x] == kosten.min() else 0.0
            continue
        besser = [y for y in tabelle[x].tolist() if kosten[y] < kosten[x]]
        for y in besser:
            a[x, y] -= 1.0 / len(besser)
    return np.linalg.solve(a, b)


@pytest.mark.parametrize("fahrzeug", S.FAHRZEUGE)
def test_zufaellig_verbessernd_gegen_lineares_system_handbeispiele(fahrzeug):
    h = S.handlandschaft(fahrzeug)
    assert G.treffer_zufaellig(h["kosten"], h["tabelle"]).tolist() == pytest.approx(_lineares_system(h["kosten"], h["tabelle"]).tolist(), abs=1e-12)


@pytest.mark.parametrize("name, landschaft", [x for x in _landschaften() if len(x[1][0]) <= 400], ids=lambda v: str(v) if isinstance(v, tuple) and len(v) == 3 else None)
def test_zufaellig_verbessernd_gegen_lineares_system(name, landschaft):
    kosten, tabelle = landschaft
    assert G.treffer_zufaellig(kosten, tabelle).tolist() == pytest.approx(_lineares_system(kosten, tabelle).tolist(), abs=1e-12)


def test_zufaellig_verbessernd_gegen_wuerfeln_im_band():
    """n = 7, eine Instanz mit zwei Optima: 20000 gewürfelte Abstiege von gleichverteilten Starts gegen den exakten Erfolg (4 Standardfehler)."""
    kandidaten = [(f, i) for f in S.FAMILIEN for i in range(6)]
    kosten, tabelle = next(S.route_landschaft(f, 7, i) for f, i in kandidaten if ev.analyse(*S.route_landschaft(f, 7, i))["zahl_optima"] >= 2)
    exakt = float(G.treffer_zufaellig(kosten, tabelle).mean())
    rng = R.SplitMix64(123)
    laeufe, treffer = 20000, 0
    for _ in range(laeufe):
        x = rng.below(len(kosten))
        while True:
            besser = [y for y in tabelle[x].tolist() if kosten[y] < kosten[x]]
            if not besser:
                break
            x = besser[rng.below(len(besser))]
        treffer += kosten[x] == kosten.min()
    se = math.sqrt(exakt * (1 - exakt) / laeufe)
    assert 0.0 < exakt < 1.0 and abs(treffer / laeufe - exakt) <= 4 * se


# ------------------------------------------------------------------------------------------------------------------ Referenzen


def _alle_permutationen(d):
    n = len(d)
    return min(sum(d[t[i]][t[(i + 1) % n]] for i in range(n)) for t in ((0,) + p for p in itertools.permutations(range(1, n))))


@pytest.mark.parametrize("familie, n, idx", [("gleich", 5, 0), ("cluster", 6, 1), ("gitter", 7, 2), ("netz", 8, 3)])
def test_held_karp_gegen_alle_permutationen_und_gegen_die_aufzaehlung(familie, n, idx):
    d = S.route_abstaende(familie, n, idx)
    assert S.held_karp(d) == pytest.approx(_alle_permutationen(d), rel=1e-12)
    assert float(S.route_landschaft(familie, n, idx)[0].min()) == pytest.approx(S.held_karp(d), rel=1e-12)


def test_held_karp_handbeispiele_und_neun_staedte():
    assert S.held_karp([list(z) for z in S.MATRIX_A]) == 17 and S.held_karp([list(z) for z in S.MATRIX_B]) == 17
    d = S.route_abstaende("gleich", 9, 0)
    assert float(S.route_landschaft("gleich", 9, 0)[0].min()) == pytest.approx(S.held_karp(d), rel=1e-12)


@pytest.mark.parametrize("familie, n, idx", [("gleich", 7, 0), ("gitter", 8, 1), ("netz", 8, 2)])
def test_abstieg_ohne_aufzaehlung_endet_wie_in_der_aufgezaehlten_landschaft(familie, n, idx):
    d = np.array(S.route_abstaende(familie, n, idx))
    kosten, tabelle = S.route_landschaft(familie, n, idx)
    a = ev.analyse(kosten, tabelle)
    touren = RT.alle_touren(n)
    for start in range(0, len(touren), max(1, len(touren) // 80)):
        t, laenge, schritte = G.abstieg_2opt(d, touren[start])
        ende = int(a["endpunkt"][start])
        assert t.tolist() == touren[ende].tolist() and schritte == int(a["schritte"][start])
        assert laenge == pytest.approx(float(kosten[ende]), rel=1e-12)


def test_abstieg_ohne_aufzaehlung_endet_in_einem_lokalen_optimum_bei_30_staedten():
    d = np.array(S.route_abstaende("gleich", 30, 0))
    rng = R.SplitMix64(5)
    tour = list(range(30))
    rng.shuffle(tour)
    start = B.tourlaenge(d.tolist(), tour)
    t, laenge, schritte = G.abstieg_2opt(d, np.array(tour))
    assert sorted(t.tolist()) == list(range(30)) and t[0] == 0 and t[1] < t[-1]
    assert laenge == pytest.approx(B.tourlaenge(d.tolist(), t.tolist()), rel=1e-12) and laenge < start and schritte > 0
    for i in range(1, 29):                                           # kein 2-opt-Zug verbessert: von Hand alle Züge nachgerechnet
        for j in range(i + 1, 30):
            if i == 1 and j == 29:
                continue
            u = t.tolist()
            u[i:j + 1] = u[i:j + 1][::-1]
            assert B.tourlaenge(d.tolist(), u) >= laenge - 1e-9


# ------------------------------------------------------------------------------------------------------------------ Kennzahlen


def test_spearman_gegen_scipy():
    stats = pytest.importorskip("scipy.stats")
    rng = R.SplitMix64(3)
    for _ in range(20):
        a = [rng.below(12) for _ in range(25)]                        # mit Gleichständen
        b = [rng.random() + 0.1 * x for x in a]
        assert G.spearman(a, b) == pytest.approx(float(stats.spearmanr(a, b)[0]), abs=1e-12)
    assert G.raenge([10, 30, 20, 30]).tolist() == [1.0, 3.5, 2.0, 3.5]     # von Hand: die zwei 30er teilen sich Rang 3 und 4


def test_erwartete_verschiedene_gegen_wuerfeln():
    a = ev.nk_eine(10, 4, 3)
    k, laeufe = 50, 4000
    rng = R.SplitMix64(8)
    gefunden = [len({int(a["endpunkt"][rng.below(1024)]) for _ in range(k)}) for _ in range(laeufe)]
    se = ev.sd(gefunden) / math.sqrt(laeufe)
    assert abs(np.mean(gefunden) - G.erwartete_verschiedene(a["groessen"], k)) <= 4 * se


def test_stichprobe_nk_trifft_die_exakte_erwartung_im_band():
    a = ev.nk_eine(12, 4, 2)
    st = ev.stichprobe_nk(a["endpunkt"], 100, 400, 7)
    erwartet = G.erwartete_verschiedene(a["groessen"], 100)
    assert abs(st["gefunden_mittel"] - erwartet) < 0.05 * erwartet
    assert st["gefunden_min"] <= st["gefunden_mittel"] <= st["gefunden_max"] <= a["zahl_optima"]
    assert st["chao_mittel"] >= st["gefunden_mittel"]                 # Chao 1 legt nie etwas ab


def test_zahl_der_optima_bei_k_gleich_n_minus_1_im_band_um_die_erwartung():
    n = 12
    zahlen = [ev.nk_eine(n, n - 1, i)["zahl_optima"] for i in range(30)]
    assert abs(np.mean(zahlen) - 2 ** n / (n + 1)) < 0.03 * 2 ** n / (n + 1)


def test_zahl_der_optima_stimmt_mit_der_zaehlung_im_nk_modul():
    for n, k, idx in NKS:
        kosten, tabelle, fitness = S.nk_landschaft(n, k, idx)
        assert ev.analyse(kosten, tabelle)["zahl_optima"] == NK.zahl_optima(fitness, n)

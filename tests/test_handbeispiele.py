"""Die Handbeispiele als exakte Tests: Sollwerte als Brüche und ganze Zahlen aus der Handrechnung bzw. aus einer eigenen Aufzählung in Brüchen."""

import itertools
from fractions import Fraction as Fr

import pytest

import ezg_basins as G
import ezg_evaluation as ev
import ezg_scenario as S

# ---------------------------------------------------------------------------------------------- 1. Der Würfel, steilster Anstieg


def _wuerfel():
    h = S.handlandschaft(S.FAHRZEUGE[0])
    return h, ev.analyse(h["kosten"], h["tabelle"], mit_regel=True)


def test_wuerfel_nachbarn_und_lokale_maxima():
    h, a = _wuerfel()
    assert h["tabelle"].tolist() == [[x ^ 1, x ^ 2, x ^ 4] for x in range(8)]
    assert h["werte"].tolist() == [1, 2, 3, 8, 4, 5, 7, 6]
    assert a["optima"].tolist() == [3, 6]                         # Zustand 3 (Fitness 8) und Zustand 6 (Fitness 7)


def test_wuerfel_steilster_anstieg_von_jedem_start():
    _, a = _wuerfel()
    assert a["zeiger"].tolist() == [4, 3, 3, 3, 6, 7, 6, 3]       # 0→4, 1→3, 2→3, 3 bleibt, 4→6, 5→7, 6 bleibt, 7→3
    assert a["endpunkt"].tolist() == [6, 3, 3, 3, 6, 3, 6, 3]     # Gebiete {1, 2, 3, 5, 7} und {0, 4, 6}
    assert a["schritte"].tolist() == [2, 1, 1, 0, 1, 2, 0, 1]     # 0→4→6 und 5→7→3 brauchen zwei Schritte
    assert ev.pfad(a["zeiger"], 5) == [5, 7, 3] and ev.pfad(a["zeiger"], 0) == [0, 4, 6] and ev.pfad(a["zeiger"], 3) == [3]


def test_wuerfel_gebiete_erfolg_und_effektive_zahl():
    _, a = _wuerfel()
    assert a["groessen"].tolist() == [5, 3]
    assert a["erfolg"] == pytest.approx(float(Fr(5, 8)), abs=1e-15)
    assert a["effektiv"] == pytest.approx(float(Fr(32, 17)), abs=1e-12)        # 1 / ((5/8)² + (3/8)²)
    assert a["groesstes_ist_global"] and a["groesstes"] == 5 / 8
    # Kosten voll gezählt: 1 für den Start plus (Schritte + 1) · 3 Nachbarn; Mittel der Schritte 8/8 = 1, also 1 + 2 · 3 = 7
    assert a["kosten_abstieg"] == pytest.approx(7.0)


# ---------------------------------------------------------------------------------------------- 2. Der Würfel, zufällig verbessernd


def test_wuerfel_zufaellig_verbessernd_von_hand():
    _, a = _wuerfel()
    soll = [Fr(1, 2), Fr(3, 4), Fr(1, 2), Fr(1), Fr(1, 4), Fr(1, 2), Fr(0), Fr(1, 2)]
    assert a["p_zufall"].tolist() == pytest.approx([float(s) for s in soll], abs=1e-12)
    assert sum(soll) / 8 == Fr(1, 2)
    assert a["erfolg_zufall"] == pytest.approx(0.5, abs=1e-12)


# ---------------------------------------------------------------------------------------------- 3. Mehrfachstart, verschiedene Optima, Chao 1


def test_mehrfachstart_formel_gegen_aufzaehlung_aller_startfolgen():
    _, a = _wuerfel()
    endpunkt = a["endpunkt"].tolist()
    soll = {1: Fr(5, 8), 2: Fr(55, 64), 3: Fr(485, 512)}
    for k, bruch in soll.items():
        treffer = sum(any(endpunkt[s] == 3 for s in folge) for folge in itertools.product(range(8), repeat=k))
        assert Fr(treffer, 8 ** k) == bruch
        assert G.mindestens_ein_treffer(5 / 8, k) == pytest.approx(float(bruch), abs=1e-12)
    assert 1 / a["erfolg"] == pytest.approx(8 / 5)


def test_erwartete_verschiedene_optima_gegen_aufzaehlung():
    _, a = _wuerfel()
    endpunkt = a["endpunkt"].tolist()
    soll = {1: Fr(1), 2: Fr(47, 32), 3: Fr(109, 64)}
    for k, bruch in soll.items():
        summe = sum(len({endpunkt[s] for s in folge}) for folge in itertools.product(range(8), repeat=k))
        assert Fr(summe, 8 ** k) == bruch
        assert G.erwartete_verschiedene(a["groessen"], k) == pytest.approx(float(bruch), abs=1e-12)


def test_erwartete_deckung_gegen_aufzaehlung():
    _, a = _wuerfel()
    endpunkt = a["endpunkt"].tolist()
    groesse = {3: 5, 6: 3}
    for k in (1, 2, 3):
        summe = sum(Fr(sum(groesse[o] for o in {endpunkt[s] for s in folge}), 8) for folge in itertools.product(range(8), repeat=k))
        assert G.erwartete_deckung(a["groessen"], k) == pytest.approx(float(summe / 8 ** k), abs=1e-12)


def test_chao1_von_hand():
    assert G.chao1([3, 1, 1, 2]) == 6.0          # 4 beobachtet, 2 Einzelfunde, 1 Doppelfund: 4 + 2²/(2·1)
    assert G.chao1([3, 1, 1, 1]) == 7.0          # kein Doppelfund: 4 + 3·2/2
    assert G.chao1([5, 4]) == 2.0                # keine Einzelfunde: nichts kommt dazu
    assert G.chao1([1]) == 1.0 and G.chao1([0, 2, 0]) == 1.0 and G.chao1([]) == 0.0


# ---------------------------------------------------------------------------------------------- 4. Rundtour, fünf Städte


def _tour_brute(matrix):
    """Unabhängiger Rechenweg in ganzen Zahlen: Touren als Tupel, 2-opt-Nachbarn = Touren mit genau zwei anderen Kanten, Abstieg als Schleife."""
    touren = [(0,) + p for p in itertools.permutations(range(1, 5)) if p[0] < p[-1]]
    kanten = {t: frozenset(frozenset((t[i], t[(i + 1) % 5])) for i in range(5)) for t in touren}
    laenge = {t: sum(matrix[t[i]][t[(i + 1) % 5]] for i in range(5)) for t in touren}
    nachbarn = {t: [u for u in touren if len(kanten[t] - kanten[u]) == 2] for t in touren}

    def ende(t):
        while True:
            bester = min(nachbarn[t], key=lambda u: laenge[u])
            if laenge[bester] >= laenge[t]:
                return t
            t = bester

    return touren, laenge, nachbarn, {t: ende(t) for t in touren}


def test_matrix_a_zwei_optima_gebiete_zehn_und_zwei_erfolg_fuenf_sechstel():
    touren, laenge, nachbarn, ende = _tour_brute(S.MATRIX_A)
    assert sorted(laenge.values()) == sorted(set(laenge.values())) and min(laenge.values()) == 17 and max(laenge.values()) == 32    # zwölf verschiedene Längen
    bestes = min(touren, key=lambda t: laenge[t])
    groessen = sorted(sum(ende[t] == o for t in touren) for o in set(ende.values()))
    assert groessen == [2, 10] and sum(ende[t] == bestes for t in touren) == 10
    h = S.handlandschaft(S.FAHRZEUGE[1])
    a = ev.analyse(h["kosten"], h["tabelle"], mit_regel=True)
    assert sorted(a["groessen"].tolist()) == [2, 10] and a["zahl_optima"] == 2
    assert a["erfolg"] == pytest.approx(float(Fr(5, 6)), abs=1e-12) and a["groesstes_ist_global"]
    assert a["erfolg_zufall"] == pytest.approx(0.5, abs=1e-12)
    assert h["werte"].min() == 17 and h["werte"].max() == 32


def test_matrix_a_zufaellig_verbessernd_in_bruechen():
    """Absorptionswahrscheinlichkeiten rückwärts in Brüchen (bester Zustand zuerst), unabhängig von der Rechnung der Demo."""
    touren, laenge, nachbarn, _ = _tour_brute(S.MATRIX_A)
    bestes = min(touren, key=lambda t: laenge[t])
    p = {}
    for t in sorted(touren, key=lambda t: laenge[t]):
        besser = [u for u in nachbarn[t] if laenge[u] < laenge[t]]
        p[t] = (Fr(1) if t == bestes else Fr(0)) if not besser else sum(p[u] for u in besser) / len(besser)
    assert sum(p.values()) / 12 == Fr(1, 2)
    h = S.handlandschaft(S.FAHRZEUGE[1])
    a = ev.analyse(h["kosten"], h["tabelle"], mit_regel=True)
    namen = ["-".join(str(s) for s in t) for t in touren]
    assert h["namen"] == namen
    assert a["p_zufall"].tolist() == pytest.approx([float(p[t]) for t in touren], abs=1e-12)


def test_matrix_b_ein_optimum_erfolg_eins():
    touren, laenge, _, ende = _tour_brute(S.MATRIX_B)
    assert len(set(laenge.values())) == 12 and min(laenge.values()) == 17 and max(laenge.values()) == 31
    assert len(set(ende.values())) == 1
    h = S.handlandschaft(S.FAHRZEUGE[2])
    a = ev.analyse(h["kosten"], h["tabelle"], mit_regel=True)
    assert a["zahl_optima"] == 1 and a["erfolg"] == 1.0 and a["erfolg_zufall"] == 1.0 and a["effektiv"] == pytest.approx(1.0)


def test_beide_matrizen_haben_dieselbe_exakte_autokorrelation_ein_fuenftel():
    import ezg_route as RT
    for fahrzeug in S.FAHRZEUGE[1:]:
        h = S.handlandschaft(fahrzeug)
        assert RT.rho_exakt(h["kosten"], h["tabelle"], 1)[0] == pytest.approx(0.2, abs=1e-12)
    assert RT.formel_2opt(5) == pytest.approx(0.2)


def test_unbekanntes_fahrzeug():
    with pytest.raises(ValueError):
        S.handlandschaft("Dreieck")

"""Zähltest: die angezeigten Auswertungen stimmen an Mini-Instanzen mit der Handzählung überein.

Budget-Einheit der Reihe ist die Auswertung, Zählweise „voll“ wie im Kopf von `ezg_basis.py`: die Bewertung der Startlösung zählt 1, danach
bewertet ein steilster Abstieg mit s Schritten (s + 1) mal alle M Nachbarn (auch im letzten Schritt, der keinen besseren findet):
1 + (s + 1) · M Auswertungen."""

import numpy as np
import pytest

import ezg_basins as G
import ezg_evaluation as ev
import ezg_scenario as S


class ZaehlFeld:
    """Kostenfeld, das jeden gelesenen Eintrag zählt (für die ausgeschriebene Schleife unten)."""

    def __init__(self, kosten):
        self.kosten, self.gelesen = kosten, 0

    def __getitem__(self, x):
        self.gelesen += 1
        return self.kosten[x]


def _abstieg_mit_zaehlung(kosten, tabelle, start):
    """Steilster Abstieg eines Starts; gezählt wird jede Bewertung: einmal der Start, danach jeder Nachbar jedes Schritts."""
    feld, x = ZaehlFeld(kosten), start
    eigen = feld[start]                                   # die Bewertung der Startlösung zählt 1
    while True:
        werte = [feld[y] for y in tabelle[x].tolist()]
        if min(werte) >= eigen:
            return feld.gelesen
        x = tabelle[x].tolist()[werte.index(min(werte))]
        eigen = min(werte)                                # schon bewertet: kein weiterer Zugriff


def test_wuerfel_von_hand_auswertungen_je_start():
    """Würfel, 3 Nachbarn je Zustand. Von Hand: Start 3 ist Optimum (0 Schritte): 1 + 3 = 4 Auswertungen; Start 1 (1 Schritt): 1 + 6 = 7;
    Start 5 (5 → 7 → 3, 2 Schritte): 1 + 9 = 10."""
    h = S.handlandschaft(S.FAHRZEUGE[0])
    a = ev.analyse(h["kosten"], h["tabelle"])
    soll = {3: 4, 1: 7, 5: 10, 0: 10, 6: 4}
    for start, zahl in soll.items():
        assert 1 + (int(a["schritte"][start]) + 1) * 3 == zahl == _abstieg_mit_zaehlung(h["kosten"], h["tabelle"], start)
    # Mittel über alle acht Starts: Schritte 2, 1, 1, 0, 1, 2, 0, 1, also 1 + (8 + 8) · 3 / 8 = 7
    assert a["kosten_abstieg"] == 7.0 == G.kosten_je_abstieg(np.array([2, 1, 1, 0, 1, 2, 0, 1]), 3)


def test_start_im_optimum_kostet_eins_plus_alle_nachbarn():
    assert G.kosten_je_abstieg(np.array([0]), 5) == 6.0                      # 1 für den Start, einmal alle 5 Nachbarn
    assert G.kosten_je_abstieg(np.array([0, 2]), 4) == 1 + (1 + 3) * 4 / 2   # Mittel aus 1 + 4 und 1 + 12


@pytest.mark.parametrize("fahrzeug", S.FAHRZEUGE[1:])
def test_rundtour_fuenf_staedte_kosten_gegen_gezaehlte_schleife(fahrzeug):
    h = S.handlandschaft(fahrzeug)
    a = ev.analyse(h["kosten"], h["tabelle"])
    gezaehlt = [_abstieg_mit_zaehlung(h["kosten"], h["tabelle"], s) for s in range(12)]
    assert gezaehlt == [1 + (int(s) + 1) * 5 for s in a["schritte"]]         # 5 Nachbarn je Tour
    assert a["kosten_abstieg"] == pytest.approx(sum(gezaehlt) / 12)


def test_aufgezaehlte_instanz_kosten_gegen_gezaehlte_schleife():
    kosten, tabelle = S.route_landschaft("gleich", 7, 0)
    a = ev.analyse(kosten, tabelle)
    gezaehlt = [_abstieg_mit_zaehlung(kosten, tabelle, s) for s in range(len(kosten))]
    assert a["kosten_abstieg"] == pytest.approx(sum(gezaehlt) / len(kosten)) and a["nachbarn"] == 14       # 7·4/2


def test_stichprobe_zaehlt_voll_eins_plus_schritte_plus_eins_mal_nachbarn():
    s = ev.stichprobe_route(12, "gleich", 0, 30)
    assert s["nachbarn"] == 12 * 9 // 2 == 54 and s["abstiege"] == 30 and len(s["verlauf"]) == 30
    assert s["kosten_abstieg"] == pytest.approx(1 + (s["schritte_mittel"] + 1) * 54)


def test_zahl_der_starts_ist_die_zahl_der_zustaende():
    assert ev.route_viele(5, 1, 0)["touren"] == 12 and ev.route_viele(6, 1, 0)["touren"] == 60          # 4!/2 und 5!/2
    assert ev.nk_eine(5, 2, 0)["zustaende"] == 32 and int(ev.nk_eine(5, 2, 0)["groessen"].sum()) == 32
    st = ev.stichprobe_nk(ev.nk_eine(5, 2, 0)["endpunkt"], 10, 7, 1)
    assert st["k"] == 10 and st["wiederholungen"] == 7 and 1 <= st["gefunden_min"] <= st["gefunden_max"] <= 10

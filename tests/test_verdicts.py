"""Verdikte an von Hand gesetzten Werten: jede Schwelle und jede Zahl im Text."""

import numpy as np

import ezg_constants as C
import ezg_evaluation as ev
import ezg_scenario as S


def test_zahlformat():
    assert ev.de(0.625, 3) == "0,625" and ev.de(-0.0361, 3) == "−0,036" and ev.de(-0.00001, 3) == "0,000" and ev.de(10418.4, 0) == "10418"
    assert ev.pz(0.0596, 2) == "5,96 %" and ev.pz(0.5) == "50,0 %"
    assert ev.band(0.2, 0.1, 2) == "0,10 bis 0,20" and ev.band(0.5, 0.5, 1) == "0,5" and ev.band(-0.05, -0.03, 2) == "−0,05 bis −0,03"
    assert ev.sd([4.0]) == 0.0 and abs(ev.sd([1.0, 3.0]) - 2 ** 0.5) < 1e-12


# ------------------------------------------------------------------------------------------------------------------ Experiment 1


def _hand(i):
    h = S.handlandschaft(S.FAHRZEUGE[i])
    return h, ev.analyse(h["kosten"], h["tabelle"], mit_regel=True)


def test_verdict_abstieg_wuerfel_steilster():
    h, a = _hand(0)
    kind, text = ev.verdict_abstieg(a, h["namen"], 5, C.REGELN[0], True, h["werte"])
    assert kind == "info"
    assert "Der steilste Anstieg von Zustand 5 führt in 2 Schritten zum lokalen Optimum 3 (Wert 8, das beste)" in text
    assert "dessen Einzugsgebiet hat 5 von 8 Starts" in text and "2 lokale Optima mit Gebieten von 5 und 3 Starts" in text
    assert "Erfolg des steilsten Anstiegs **0,625**" in text and "effektive Zahl der Optima 1,88" in text
    assert "Zum Vergleich die Regel „zufällig verbessernd“: Erfolg 0,500." in text


def test_verdict_abstieg_nennt_das_nicht_beste_optimum():
    h, a = _hand(0)
    text = ev.verdict_abstieg(a, h["namen"], 0, C.REGELN[0], True, h["werte"])[1]
    assert "von Zustand 0 führt in 2 Schritten zum lokalen Optimum 6 (Wert 7, nicht das beste)" in text and "hat 3 von 8 Starts" in text
    text = ev.verdict_abstieg(a, h["namen"], 3, C.REGELN[0], True, h["werte"])[1]
    assert "von Zustand 3 führt in 0 Schritten zum lokalen Optimum 3" in text


def test_verdict_abstieg_zufaellig_verbessernd():
    h, a = _hand(0)
    kind, text = ev.verdict_abstieg(a, h["namen"], 4, C.REGELN[1], True, h["werte"])
    assert kind == "info" and "erreicht dieser Start das Beste mit Wahrscheinlichkeit 0,250" in text and "im Mittel über alle Starts **0,500**" in text
    assert "dieselben Optima, andere Gebiete" in text


def test_verdict_abstieg_rundtour_matrix_a_und_b():
    h, a = _hand(1)
    kind, text = ev.verdict_abstieg(a, h["namen"], 0, C.REGELN[0], False, h["werte"])
    assert kind == "info" and "Der steilste Abstieg von Zustand 0-1-2-3-4" in text and "Gebieten von 10 und 2 Starts" in text
    assert "Erfolg des steilsten Abstiegs **0,833**" in text and "Erfolg 0,500" in text
    h, a = _hand(2)
    kind, text = ev.verdict_abstieg(a, h["namen"], 7, C.REGELN[1], False, h["werte"])
    assert kind == "success" and "**ein** lokales Optimum" in text and "der Erfolg ist **1** bei beiden Regeln" in text and "(Wert 17, das beste)" in text
    assert "12 von 12 Starts" in text


# ------------------------------------------------------------------------------------------------------------------ Experiment 2 und 6


def _zeile(familie, idx, optima, erfolg, zufall, glob=True):
    return {"familie": familie, "idx": idx, "optima": optima, "erfolg": erfolg, "groesstes_ist_global": glob, "schritte_mittel": 4.0, "schritte_max": 9,
            "kosten_abstieg": 135.0, "erfolg_zufall": zufall, "gleichstaende": 0}


def test_verdict_route_nennt_zaehlungen_und_autokorrelation():
    r = ev.zusammenfassung_route(9, [_zeile("gleich", 0, 1, 1.0, 1.0), _zeile("gleich", 1, 2, 0.6, 0.5), _zeile("gitter", 0, 4, 0.4, 0.45, False), _zeile("netz", 0, 1, 1.0, 1.0)])
    kind, text = ev.verdict_route(r)
    assert kind == "info"
    assert "n = 9, 4 Instanzen aus 3 Familien, alle 20160 Touren als Start" in text and "im Mittel **2,00** lokale Optima (höchstens 4; 2 Instanzen haben genau eines)" in text
    assert "Erfolg im Mittel **0,750**, von 0,400 bis 1,000" in text and "In 3 von 4 Instanzen hat das globale Optimum das größte Einzugsgebiet" in text
    assert "dieselbe Zahl (0,7037)" in text
    assert r["erfolg_unter_halb"] == 1 and r["gleichstand_instanzen"] == 0 and r["touren"] == 20160 and r["nachbarn"] == 27


def test_verdict_route_ohne_schwankung_meldet_keine():
    r = ev.zusammenfassung_route(5, [_zeile("gleich", 0, 1, 1.0, 1.0), _zeile("netz", 0, 1, 1.0, 1.0)])
    kind, text = ev.verdict_route(r)
    assert kind == "info" and "ist der Erfolg in allen Instanzen gleich" in text and "von 1,000 bis 1,000" in text


def test_verdict_regel_zaehlt_schlechter_gleich_besser():
    r = ev.zusammenfassung_route(9, [_zeile("gleich", 0, 1, 1.0, 1.0), _zeile("gleich", 1, 2, 0.6, 0.5), _zeile("gitter", 0, 4, 0.4, 0.45), _zeile("netz", 0, 2, 0.8, 0.61)])
    kind, text = ev.verdict_regel(r)
    assert kind == "info"
    assert "n = 9, 4 Instanzen: Erfolg steilster Abstieg im Mittel 0,700, zufällig verbessernd 0,640" in text
    assert "(Differenz −0,060, je Instanz von −0,190 bis 0,050)" in text and "in 2 Instanzen schlechter, in 1 gleich und in 1 besser" in text
    assert "Landschaft **und** Regel" in text


def test_verdict_regel_ohne_unterschied_meldet_keinen():
    r = ev.zusammenfassung_route(5, [_zeile("gleich", 0, 1, 1.0, 1.0), _zeile("netz", 0, 1, 1.0, 1.0)])
    kind, text = ev.verdict_regel(r)
    assert kind == "info" and "die Regel macht keinen Unterschied" in text and "in 0 Instanzen schlechter, in 2 gleich und in 0 besser" in text


# ------------------------------------------------------------------------------------------------------------------ Experiment 3


def _s(verschiedene, treffer, bewiesen=False):
    return {"n": 30, "familie": "gleich", "idx": 0, "abstiege": 200, "beste": 1.0, "referenz": 1.0, "bewiesen": bewiesen, "treffer": treffer, "erfolg": treffer / 200,
            "verschiedene": verschiedene, "verlauf": [], "chao": 1.0, "kosten_abstieg": 10436.85, "schritte_mittel": 24.8, "nachbarn": 405}


def test_verdict_route_stichprobe_nicht_bewiesen():
    kind, text = ev.verdict_route_stichprobe(_s(70, 13))
    assert kind == "info"
    assert "n = 30, gleichverteilt, eine Instanz, 200 steilste Abstiege von Zufallstouren: 13 erreichen die beste in dieser Stichprobe gefundene Tour" in text
    assert "nicht bewiesen optimal" in text and "**6,5 %**" in text and "70 verschiedene Endpunkte" in text and "10437 Auswertungen (voll gezählt)" in text
    assert "ist der wahre Erfolg kleiner" in text and "Untergrenze" in text


def test_verdict_route_stichprobe_saettigung_ab_neun_zehnteln():
    assert ev.verdict_route_stichprobe(_s(179, 1))[0] == "info"                 # 89,5 % verschiedene
    kind, text = ev.verdict_route_stichprobe(_s(180, 1))                         # genau 90 %
    assert kind == "warning" and "**gesättigt**" in text and "(180 von 200)" in text and "Untergrenze" in text


def test_verdict_route_stichprobe_bewiesen():
    kind, text = ev.verdict_route_stichprobe(_s(4, 150, bewiesen=True))
    assert kind == "info" and "150 erreichen die bewiesen kürzeste Tour" in text and "**75,0 %**" in text and "wahre Erfolg kleiner" not in text


# ------------------------------------------------------------------------------------------------------------------ Experiment 4 und 5


def _a(groessen, erfolg, spearman=0.84):
    g = np.array(groessen)
    return {"zahl_optima": len(g), "zustaende": int(g.sum()), "groessen": g, "groesstes": float(g.max() / g.sum()), "top10": float(np.sort(g)[::-1][:10].sum() / g.sum()),
            "erfolg": erfolg, "effektiv": float(1 / np.sum((g / g.sum()) ** 2)), "spearman": spearman}


def _v(k=4, n=16):
    return {"instanzen": 10, "optima_min": 128, "optima_max": 239, "optima_mittel": 171.7, "erfolg_min": 0.0114, "erfolg_max": 0.1697, "erwartung_voll": 2 ** n / (n + 1)}


def test_verdict_nk_nennt_alle_zahlen():
    a = _a([40, 30, 20, 10], 0.4)
    kind, text = ev.verdict_nk(a, 16, 4, _v())
    assert kind == "info"
    assert "N = 16, K = 4, diese Landschaft: **4** Einzugsgebiete auf 100 Starts" in text and "das größte hat 40,0 % der Starts" in text and "zehn größten zusammen 100,0 %" in text
    assert "Erfolg des steilsten Anstiegs **40,00 %**" in text and "effektive Zahl 3,3" in text and "Größe seines Gebiets: 0,84" in text
    assert "Über 10 Landschaften gleichen K: 128 bis 239 Optima (Mittel 171,7), Erfolg 1,14 % bis 16,97 %" in text and "2^N/(N+1)" not in text


def test_verdict_nk_ein_optimum_und_k_gleich_n_minus_1():
    kind, text = ev.verdict_nk(_a([100], 1.0, None), 16, 0, _v())
    assert kind == "success" and "nur ein Optimum" in text and "Rangkorrelation" not in text
    kind, text = ev.verdict_nk(_a([40, 30, 20, 10], 0.4), 16, 15, _v())
    assert kind == "info" and "2^N/(N+1) = 3855,1" in text


def _st(k, gefunden, chao):
    return {"k": k, "wiederholungen": 100, "gefunden_mittel": gefunden, "gefunden_min": 1, "gefunden_max": 4, "chao_mittel": chao, "chao_min": 1.0, "chao_max": 9.0}


def test_verdict_chao_warnt_unter_neun_zehnteln():
    a = _a([40, 30, 20, 10], 0.4)
    kind, text = ev.verdict_chao(a, _st(2, 1.7, 2.0))
    # exakte Erwartung für k = 2: Summe 1 - (1 - p)² = 0,64 + 0,51 + 0,36 + 0,19 = 1,70; Deckung: 0,4·0,64 + 0,3·0,51 + 0,2·0,36 + 0,1·0,19 = 0,5
    assert kind == "warning"
    assert "2 Abstiege von Zufallsstarts, 100 Wiederholungen: gefunden im Mittel 1,7 der 4 Optima (exakte Erwartung 1,7, das sind 42,5 %)" in text
    assert "decken erwartet 50,0 % der Starts" in text and "Chao 1 schätzt im Mittel 2,0, das 0,50-Fache der wahren Zahl" in text and "**Untergrenze**" in text
    assert ev.verdict_chao(a, _st(2, 1.7, 3.59))[0] == "warning"                 # 0,8975
    kind, text = ev.verdict_chao(a, _st(2, 1.7, 3.6))                            # genau 0,9
    assert kind == "info" and "im Mittel mindestens bei 0,9 der wahren Zahl" in text and "Untergrenze" in text

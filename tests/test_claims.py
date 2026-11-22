"""Claims: jede Zahl der README gegen die eingefrorene Messung (`ezg_messung.json`) bzw. gegen eine Rechnung.

Die Messung selbst wird in tests/test_messung.py in Teilen neu gerechnet, die Handbeispiele in tests/test_handbeispiele.py. Hier steht je Aussage
der README ein Test mit ihrer Voraussetzung. `kennzahlen` leitet die Zahlen des Fließtexts aus der Messung ab; die README wurde aus denselben
Werten gefüllt, der Test hält beide zusammen."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

import ezg_evaluation as ev
import ezg_route as RT
import ezg_texts as T

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
M = ev.lade_messung()
REIHEN = ("A", "B")


def _route(n=None):
    return [z for r in REIHEN for z in M["route"]["reihen"][r] if n is None or z["n"] == n]


def _stich(n, familie="gleich"):
    return [z for r in REIHEN for z in M["route_stichprobe"]["reihen"][r] if z["n"] == n and z["familie"] == familie]


def _nk(k=None):
    return [z for r in REIHEN for z in M["nk"]["reihen"][r] if k is None or z["k"] == k]


def _chao(k, abstiege):
    return [z for r in REIHEN for z in M["chao"]["reihen"][r] if z["k"] == k and z["abstiege"] == abstiege]


def _b(zeilen, feld, stellen):
    a, b = (z[feld] for z in zeilen)
    return ev.band(a, b, stellen)


def _bp(zeilen, feld, stellen=1, index=None):
    a, b = ((z[feld] if index is None else z[feld][index]) for z in zeilen)
    return ev.band(100 * a, 100 * b, stellen) + " %"


def kennzahlen() -> dict:
    """Textbausteine der README, abgeleitet aus der Messung."""
    def chao(k, ab):
        z = _chao(k, ab)
        return f"{ev.de(min(x['verh_min'] for x in z), 2)}- bis {ev.de(max(x['verh_max'] for x in z), 2)}"

    return {
        "OPT_ROUTE_MIN": ev.de(min(z["optima_mittel"] for z in _route()), 1), "OPT_ROUTE_MAX": ev.de(max(z["optima_mittel"] for z in _route()), 1),
        "ERF_ROUTE_MIN": ev.de(min(z["erfolg_mittel"] for z in _route()), 2), "ERF_ROUTE_MAX": ev.de(max(z["erfolg_mittel"] for z in _route()), 2),
        "ERF9_MIN": ev.de(min(z["erfolg_min"] for z in _route(9)), 3),
        "ERF7": _b(_route(7), "erfolg_mittel", 3), "ERF8": _b(_route(8), "erfolg_mittel", 3), "ERF9": _b(_route(9), "erfolg_mittel", 3), "ERF10": _b(_route(10), "erfolg_mittel", 3),
        "GLOBAL_ZAHL": str(sum(z["groesstes_ist_global"] for z in _route())), "EIN9": str(sum(z["ein_optimum"] for z in _route(9))),
        "SCHRITTE_MIN": ev.de(min(z["schritte_mittel"] for z in _route()), 1), "SCHRITTE_MAX": ev.de(max(z["schritte_mittel"] for z in _route()), 1),
        "SCHRITTE_HOECHSTENS": str(max(z["schritte_max"] for z in _route())),
        "REGEL_ROUTE_MIN": ev.de(min(-z["diff_mittel"] for z in _route()), 3), "REGEL_ROUTE_MAX": ev.de(max(-z["diff_mittel"] for z in _route()), 3),
        "REGEL_BESSER_ROUTE": str(sum(z["zufall_besser"] for z in _route())), "REGEL_BESSER_NK": str(sum(z["zufall_besser"] for z in _nk())),
        "REGEL_NK2": ev.band(*(-z["diff_mittel"] for z in _nk(2)), 3), "REGEL_NK2_ZAHL": " und ".join(str(z["zufall_schlechter"]) for z in _nk(2)),
        "NK2_OPT": _b(_nk(2), "optima_mittel", 1), "NK4_OPT": _b(_nk(4), "optima_mittel", 1), "NK8_OPT": _b(_nk(8), "optima_mittel", 1),
        "NK2_ERFOLG_Z": _b(_nk(2), "erfolg_mittel", 3), "NK4_ERFOLG_Z": _b(_nk(4), "erfolg_mittel", 3), "NK8_ERFOLG_Z": _b(_nk(8), "erfolg_mittel", 4),
        "NK4_ERFOLG": _bp(_nk(4), "erfolg_mittel"), "NK4_GROESSTES": _bp(_nk(4), "groesstes_mittel"), "NK4_TOP10": _bp(_nk(4), "top10_mittel", 0),
        "NK4_GEF100": _bp(_nk(4), "gefunden_mittel", 1, 1), "NK8_GEF100": _bp(_nk(8), "gefunden_mittel", 1, 1),
        "NK8_STARTS": ev.band(*(1 / z["erfolg_mittel"] for z in _nk(8)), 0),
        "SPEARMAN_MIN": ev.de(min(z["spearman_mittel"] for z in _nk()), 2), "SPEARMAN_MAX": ev.de(max(z["spearman_mittel"] for z in _nk()), 2),
        "OPT1_MIN": str(min(z["optima_min"] for z in _nk(1))), "OPT1_MAX": str(max(z["optima_max"] for z in _nk(1))),
        "CHAO8_100": chao(8, 100), "CHAO4_100": chao(4, 100), "CHAO8_1000": chao(8, 1000), "CHAO4_1000": chao(4, 1000),
        "ST12": _b(_stich(12), "erfolg_mittel", 3), "ST13": _b(_stich(13), "erfolg_mittel", 3), "ST30": _b(_stich(30), "erfolg_mittel", 3), "ST50": _b(_stich(50), "erfolg_mittel", 3),
        "ST12_SPANNE": f"{ev.de(min(z['erfolg_min'] for z in _stich(12)), 3)} und {ev.de(max(z['erfolg_max'] for z in _stich(12)), 3)}",
        "HK_ZAHL": str(sum(z["beste_gleich_referenz"] for r in REIHEN for z in M["route_stichprobe"]["reihen"][r] if z["bewiesen"])),
        "GITTER50": _b(_stich(50, "gitter"), "verschiedene_mittel", 0),
        "KOSTEN13": _b(_stich(13), "kosten_abstieg", 0), "KOSTEN30": _b(_stich(30), "kosten_abstieg", 0), "KOSTEN50": _b(_stich(50), "kosten_abstieg", 0),
        "TREFFER30": ev.band(*(round(z["kosten_abstieg"] / z["erfolg_mittel"], -3) for z in _stich(30)), 0),
    }


KZ = kennzahlen()


def _satz(teil: str) -> str:
    assert teil in README, f"README nennt nicht: {teil}"
    return teil


# ------------------------------------------------------------------------------------------------------------------ Tabellen und Texte


def test_readme_hat_keine_offenen_platzhalter():
    assert "@@" not in README
    assert "TODO" not in README.replace("<!-- TODO nach dem Deploy", "")


def test_tabellen_der_readme_stammen_aus_der_messung():
    for tabelle in (ev.tabelle_route(M), ev.tabelle_route_regel(M), ev.tabelle_route_stichprobe(M), ev.tabelle_nk(M), ev.tabelle_nk_gefunden(M),
                    ev.tabelle_nk_regel(M), ev.tabelle_chao(M)):
        assert tabelle in README


def test_grenzen_stehen_wortgleich_in_app_und_readme():
    assert T.GRENZEN.strip() in README


def test_messung_nennt_quelle_und_stand_je_teil():
    for teil in ("route", "route_stichprobe", "nk", "chao"):
        assert M[teil]["quelle"].startswith("tools/ezg_make_messung.py") and M[teil]["stand"] == "2026-11-21"
    _satz("Stand 2026-11-21")


# ------------------------------------------------------------------------------------------------------------------ Rundtour aufgezählt


def test_kernabsatz_rundtour():
    _satz(f"im Mittel {KZ['OPT_ROUTE_MIN']} bis {KZ['OPT_ROUTE_MAX']} lokale Optima, der Erfolg liegt im Mittel bei {KZ['ERF_ROUTE_MIN']} bis {KZ['ERF_ROUTE_MAX']} "
          f"und reicht bei 9 Städten doch von {KZ['ERF9_MIN']} bis 1,000 (240 Instanzen)")
    assert len(_route()) == 8 and all(1.0 < z["optima_mittel"] < 2.5 and 0.8 < z["erfolg_mittel"] < 0.95 for z in _route())
    assert sum(z["instanzen"] for z in _route(9)) == 240 and all(z["erfolg_max"] == 1.0 for z in _route(9))
    assert all(z["rho1"] == pytest.approx(RT.formel_2opt(z["n"])) for z in _route()) and ev.de(RT.formel_2opt(9), 4) == "0,7037"
    _satz(f"bei n = 9 reicht der Erfolg über 240 Instanzen von {KZ['ERF9_MIN']} bis 1,000; die exakte Autokorrelation ist in allen 0,7037")


def test_globales_optimum_hat_fast_immer_das_groesste_gebiet():
    assert sum(z["instanzen"] for z in _route()) == 800
    _satz(f"in {KZ['GLOBAL_ZAHL']} von 800 Instanzen (n = 7 bis 10, beide Messreihen)")
    assert 0.95 * 800 < int(KZ["GLOBAL_ZAHL"]) < 800                          # fast immer, nicht immer
    ein = sum(z["ein_optimum"] for z in _route())                              # bei einem Optimum gilt es von selbst; Rest: mindestens zwei Optima
    _satz(f"Davon haben {ein} nur ein Optimum, dort gilt das von selbst; unter den übrigen {800 - ein} Instanzen mit mindestens zwei Optima hat das globale "
          f"Optimum in {int(KZ['GLOBAL_ZAHL']) - ein} das größte Gebiet")


def test_wenige_optima_kein_gleichstand_kurze_abstiege():
    _satz(f"genau ein Optimum haben bei n = 9 {KZ['EIN9']} von 240 Instanzen")
    assert all(z["gleichstand_instanzen"] == 0 for z in _route())
    _satz("in keiner der 800 Instanzen waren die zwei besten Nachbarn irgendeiner Tour gleich gut")
    _satz(f"im Mittel {KZ['SCHRITTE_MIN']} bis {KZ['SCHRITTE_MAX']} Schritte, höchstens {KZ['SCHRITTE_HOECHSTENS']}")
    for z in _route():
        assert z["touren"] == {7: 360, 8: 2520, 9: 20160, 10: 181440}[z["n"]] and z["familien"] == 4
        assert sum(z["optima_haeufigkeit"].values()) == z["instanzen"] and z["optima_haeufigkeit"]["1"] == z["ein_optimum"]


def test_korrekturzeile_erfolg_der_rundtour_liegt_im_band_der_vormessung():
    _satz(f"| Rundtour aufgezählt, n = 7 / 8 / 9 / 10: Erfolg | 0,940 / 0,897 / 0,846 / 0,863 | {KZ['ERF7']} / {KZ['ERF8']} / {KZ['ERF9']} / {KZ['ERF10']} |")
    for n, alt in ((7, 0.940), (8, 0.897), (9, 0.846), (10, 0.863)):
        assert all(abs(z["erfolg_mittel"] - alt) < 0.06 for z in _route(n))


# ------------------------------------------------------------------------------------------------------------------ Stichprobe Rundtour


def test_stichproben_gleichverteilt_und_referenz():
    _satz(f"| Rundtour, Stichprobe gleichverteilt, n = 12 / 13 / 30 / 50 | 0,813 / 0,650 / 0,128 / 0,017 | {KZ['ST12']} / {KZ['ST13']} / {KZ['ST30']} / {KZ['ST50']} |")
    _satz(f"kleinster und größter Erfolg einer Instanz bei n = 12: {KZ['ST12_SPANNE']}")
    # der Erfolg fällt mit n: in beiden Messreihen liegt n = 30 unter n = 13 und n = 50 unter n = 30
    for i in range(2):
        assert _stich(13)[i]["erfolg_mittel"] > _stich(30)[i]["erfolg_mittel"] > _stich(50)[i]["erfolg_mittel"]
    bewiesen = [z for r in REIHEN for z in M["route_stichprobe"]["reihen"][r] if z["bewiesen"]]
    assert len(bewiesen) == 16 and all(z["n"] in (12, 13) and z["beste_gleich_referenz"] == z["instanzen"] == 5 and z["abstiege"] == 2000 for z in bewiesen)
    _satz(f"fand die Stichprobe in allen {KZ['HK_ZAHL']} Instanzen die bewiesen kürzeste Tour (2000 Abstiege je Instanz)")
    assert KZ["HK_ZAHL"] == "80"


def test_saettigung_bei_gitter_50_und_kosten():
    for z in _stich(50, "gitter"):
        assert z["abstiege"] == 500 and z["verschiedene_min"] >= 0.9 * 500 and z["erfolg_mittel"] < 0.005
    _satz(f"enden von 500 Abstiegen im Mittel {KZ['GITTER50']} an verschiedenen Endpunkten")
    _satz(f"ein Abstieg kostet im Mittel {KZ['KOSTEN13']} (n = 13), {KZ['KOSTEN30']} (n = 30) und {KZ['KOSTEN50']} (n = 50) Auswertungen")
    _satz(f"bei n = 30 etwa {KZ['TREFFER30']} Auswertungen bis zum ersten Treffer")
    for i in range(2):
        assert _stich(13)[i]["kosten_abstieg"] < _stich(30)[i]["kosten_abstieg"] < _stich(50)[i]["kosten_abstieg"]


# ------------------------------------------------------------------------------------------------------------------ NK


def test_kernabsatz_nk():
    _satz(f"hat K = 4 im Mittel {KZ['NK4_OPT']} Einzugsgebiete, das größte fasst {KZ['NK4_GROESSTES']} der Starts, der Erfolg ist {KZ['NK4_ERFOLG']}")
    _satz(f"100 Abstiege finden erwartet {KZ['NK4_GEF100']} (K = 4) bzw. {KZ['NK8_GEF100']} (K = 8) der Optima")
    _satz(f"liegt dann bei K = 8 beim {KZ['CHAO8_100']}-Fachen der wahren Zahl")
    assert all(z["ks"] == [10, 100, 1000, 10000] and z["instanzen"] == 30 and z["zustaende"] == 65536 for z in _nk())
    # Monotonie über K in beiden Messreihen: mehr Optima, kleinerer Erfolg, kleineres größtes Gebiet
    for r in REIHEN:
        zeilen = M["nk"]["reihen"][r]
        for a, b in zip(zeilen, zeilen[1:]):
            assert a["optima_mittel"] < b["optima_mittel"] and a["erfolg_mittel"] > b["erfolg_mittel"] and a["groesstes_mittel"] > b["groesstes_mittel"]
            assert all(x >= y for x, y in zip(a["gefunden_mittel"], b["gefunden_mittel"]))


def test_korrekturzeilen_nk():
    _satz(f"| NK, N = 16: lokale Optima bei K = 2 / 4 / 8 | 24,7 / 126,2 / 761,1 | {KZ['NK2_OPT']} / {KZ['NK4_OPT']} / {KZ['NK8_OPT']} |")
    _satz(f"| NK, N = 16: Erfolg bei K = 2 / 4 / 8 | 0,224 (zweite Rechnung 0,206) / 0,060 / 0,011 | {KZ['NK2_ERFOLG_Z']} / {KZ['NK4_ERFOLG_Z']} / {KZ['NK8_ERFOLG_Z']} |")
    _satz(f"| NK, K = 4: größtes Gebiet und zehn größte | 7,9 % und 41 % | {KZ['NK4_GROESSTES']} und {KZ['NK4_TOP10']} |")
    _satz(f"| NK: gefunden nach 100 Abstiegen, K = 4 / 8 | 38,8 % / 11,3 % | {KZ['NK4_GEF100']} / {KZ['NK8_GEF100']} |")
    # die Verschiebung ist echt: beide Messreihen liegen bei den Optima über und beim Erfolg unter der Vormessung
    for k, optima, erfolg in ((2, 24.7, 0.206), (4, 126.2, 0.060), (8, 761.1, 0.0094)):
        assert all(z["optima_mittel"] > optima and z["erfolg_mittel"] < erfolg for z in _nk(k))


def test_hoehe_und_groesse_optima_bei_k1_und_starts_bei_k8():
    assert len(_nk()) == 10 and all(z["spearman_mittel"] > 0.7 for z in _nk())
    _satz(f"liegt in den 10 Zellen (5 K × 2 Messreihen) bei {KZ['SPEARMAN_MIN']} bis {KZ['SPEARMAN_MAX']}")
    _satz(f"bei K = 1 haben die 60 Landschaften zwischen {KZ['OPT1_MIN']} und {KZ['OPT1_MAX']} Optima")
    _satz(f"ist der Erfolg {KZ['NK8_ERFOLG_Z']}: rechnerisch braucht es 1/p, etwa {KZ['NK8_STARTS']} Zufallsstarts")


def test_chao_unterschaetzt_in_allen_acht_zellen():
    zellen = [z for r in REIHEN for z in M["chao"]["reihen"][r]]
    assert len(zellen) == 8 and all(z["verh_max"] < 1 and z["instanzen"] == 20 and z["wiederholungen"] == 100 for z in zellen)
    assert all(z["gefunden_mittel"] < z["chao_mittel"] < z["wahr_mittel"] for z in zellen)
    _satz(f"bei K = 8 und 100 Abstiegen liegt die Schätzung beim {KZ['CHAO8_100']}-Fachen der wahren Zahl, bei K = 4 beim {KZ['CHAO4_100']}-Fachen")
    _satz(f"nach 1000 Abstiegen beim {KZ['CHAO8_1000']}-Fachen (K = 8) bzw. {KZ['CHAO4_1000']}-Fachen (K = 4)")
    for k in (4, 8):                                                           # mehr Abstiege, bessere Schätzung
        for a, b in zip(_chao(k, 100), _chao(k, 1000)):
            assert a["verh_mittel"] < b["verh_mittel"]


# ------------------------------------------------------------------------------------------------------------------ Regel


def test_regel_verschiebt_den_erfolg_aber_nicht_immer_nach_unten():
    _satz(f"der Erfolg sinkt im Mittel um {KZ['REGEL_ROUTE_MIN']} bis {KZ['REGEL_ROUTE_MAX']} (Rundtour, n = 7 bis 10) und um {KZ['REGEL_NK2']} (NK, K = 2)")
    _satz(f"| Regel „zufällig verbessernd“, NK K = 2 | im Mittel um 0,035 schlechter, in 25 von 30 Landschaften | um {KZ['REGEL_NK2']}, in {KZ['REGEL_NK2_ZAHL']} von 30 |")
    assert all(z["diff_mittel"] < 0 for z in _route() + _nk())                 # im Mittel schlechter in allen 18 Zellen
    assert all(z["zufall_schlechter"] + z["zufall_gleich"] + z["zufall_besser"] == z["instanzen"] for z in _route() + _nk())
    _satz(f"in {KZ['REGEL_BESSER_ROUTE']} von 800 Instanzen besser, beim NK-Modell in {KZ['REGEL_BESSER_NK']} von 300 Landschaften")
    assert int(KZ["REGEL_BESSER_ROUTE"]) > 0 and int(KZ["REGEL_BESSER_NK"]) > 0 and sum(z["instanzen"] for z in _nk()) == 300
    # „gleich“ sind bei der Rundtour genau die Instanzen mit einem Optimum (in jeder der acht Zellen)
    assert len(_route()) == 8 and all(z["zufall_gleich"] == z["ein_optimum"] for z in _route())
    _satz("„Gleich“ sind bei der Rundtour genau die Instanzen mit nur einem Optimum (in jeder der acht Zellen;")


# ------------------------------------------------------------------------------------------------------------------ Testzahl, Struktur


def test_testzahl_der_readme_stimmt_mit_der_suite():
    m = re.search(r"\*\*(\d+) Tests\*\*", README)
    assert m, "README nennt keine Testzahl"
    aus = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "tests"], cwd=ROOT, capture_output=True, text=True, timeout=300)
    gesammelt = re.search(r"(\d+) tests? collected", aus.stdout)
    assert gesammelt and int(gesammelt.group(1)) == int(m.group(1)), aus.stdout[-300:]


def test_readme_pflichtabschnitte_in_reihenfolge():
    abschnitte = ["## Kernfrage", "## Befunde und Korrekturen", "## Modell", "## Methodik", "## Befunde (gemessen, keine Behauptungen)", "### Zahl → Test",
                  "## Ehrliche Grenzen", "## 🚧 Bewusst nicht enthalten / nicht gemessen", "## Tests", "## Dateistruktur", "## Lokal ausführen"]
    stellen = [README.index(a) for a in abschnitte]
    assert stellen == sorted(stellen)


def test_dateien_der_dateistruktur_existieren():
    for name in re.findall(r"`((?:ezg_|tools/ezg_)[a-z_]+\.(?:py|json))`", README):
        assert (ROOT / name).exists(), name
    for pfad in ROOT.glob("ezg_*.py"):
        assert f"`{pfad.name}`" in README, pfad.name

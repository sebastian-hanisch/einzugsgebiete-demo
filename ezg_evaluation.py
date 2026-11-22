"""Auswertungen der Experimente, Tabellen der eingefrorenen Messung und alle Verdikte als reine Funktionen (Art, Text).

Zähleinheiten: „Start“ (ein Zustand, von dem ein Abstieg beginnt), „Instanz“ (eine Landschaft), „Auswertung“ (ein bewerteter Nachbar).
Abstiegsregel ist der steilste Abstieg, wo nichts anderes steht; Zählweise „voll“. Die Rechenfunktionen nutzt auch `tools/ezg_make_messung.py`."""

import collections
import json
import math
from pathlib import Path

import numpy as np

import ezg_basis as B
import ezg_basins as G
import ezg_constants as C
import ezg_rng as R
import ezg_rngblock as RB
import ezg_route as RT
import ezg_scenario as S

MESSUNG_PFAD = Path(__file__).resolve().parent / "ezg_messung.json"


def de(x: float, stellen: int = 3) -> str:
    """Zahl mit Dezimalkomma und echtem Minuszeichen (−). Ein Ergebnis, das zu null rundet, bekommt kein Minuszeichen."""
    text = f"{x:.{stellen}f}"
    if float(text) == 0.0:
        text = text.lstrip("-")
    return text.replace(".", ",").replace("-", "−")


def pz(x: float, stellen: int = 1) -> str:
    """Anteil als Prozentzahl mit Dezimalkomma."""
    return f"{de(100.0 * x, stellen)} %"


def band(a: float, b: float, stellen: int = 3) -> str:
    """Zwei Messreihen als Band „kleiner bis größer“; gleiche gerundete Werte nur einmal."""
    lo, hi = de(min(a, b), stellen), de(max(a, b), stellen)
    return lo if lo == hi else f"{lo} bis {hi}"


def sd(werte) -> float:
    w = np.asarray(werte, dtype=float)
    return float(w.std(ddof=1)) if len(w) > 1 else 0.0


# --------------------------------------------------------------------------------------------------------------------- eine Landschaft


def analyse(kosten: np.ndarray, tabelle: np.ndarray, mit_regel: bool = False) -> dict:
    """Steilster Abstieg von jedem Start: Zeiger, Endpunkte, Gebiete, Erfolg, effektive Zahl, Kosten je Abstieg (voll gezählt)."""
    zeiger = G.bester_nachbar(kosten, tabelle)
    endpunkt, schritte = G.abstiege(zeiger)
    optima, groessen = G.gebiete(endpunkt)
    glob = G.globale_maske(kosten)
    out = {
        "zeiger": zeiger, "endpunkt": endpunkt, "schritte": schritte, "optima": optima, "groessen": groessen,
        "zustaende": int(len(kosten)), "nachbarn": int(tabelle.shape[1]), "zahl_optima": int(len(optima)),
        "erfolg": G.erfolg(kosten, endpunkt), "effektiv": G.effektive_zahl(groessen),
        "groesstes": float(groessen.max() / len(kosten)), "groesstes_ist_global": bool(glob[optima[int(np.argmax(groessen))]]),
        "global": glob, "schritte_mittel": float(schritte.mean()), "schritte_max": int(schritte.max()),
        "kosten_abstieg": G.kosten_je_abstieg(schritte, tabelle.shape[1]), "gleichstaende": G.gleichstaende(kosten, tabelle),
    }
    if mit_regel:
        out["p_zufall"] = G.treffer_zufaellig(kosten, tabelle)
        out["erfolg_zufall"] = float(out["p_zufall"].mean())
    return out


def pfad(zeiger: np.ndarray, start: int) -> list:
    """Zustände des steilsten Abstiegs ab `start` (einschließlich Start und Endpunkt)."""
    weg = [int(start)]
    while int(zeiger[weg[-1]]) != weg[-1]:
        weg.append(int(zeiger[weg[-1]]))
    return weg


# --------------------------------------------------------------------------------------------------------------------- viele Instanzen


def route_viele(n: int, je_familie: int, start: int, mit_regel: bool = True, familien=S.FAMILIEN) -> dict:
    """Aufgezählte Rundtouren: je Instanz Zahl der Optima, Erfolg (beide Regeln), Schritte, Kosten; dazu die Zusammenfassung."""
    zeilen = []
    for familie in familien:
        for i in range(je_familie):
            kosten, tabelle = S.route_landschaft(familie, n, start + i)
            a = analyse(kosten, tabelle, mit_regel)
            zeilen.append({
                "familie": familie, "idx": start + i, "optima": a["zahl_optima"], "erfolg": a["erfolg"], "groesstes_ist_global": a["groesstes_ist_global"],
                "schritte_mittel": a["schritte_mittel"], "schritte_max": a["schritte_max"], "kosten_abstieg": a["kosten_abstieg"],
                "erfolg_zufall": a.get("erfolg_zufall"), "gleichstaende": a["gleichstaende"],
            })
    return zusammenfassung_route(n, zeilen)


def zusammenfassung_route(n: int, zeilen: list) -> dict:
    erfolg = [z["erfolg"] for z in zeilen]
    out = {
        "n": n, "zeilen": zeilen, "instanzen": len(zeilen), "familien": len({z["familie"] for z in zeilen}),
        "touren": math.factorial(n - 1) // 2, "nachbarn": n * (n - 3) // 2, "rho1": RT.formel_2opt(n),
        "optima_mittel": float(np.mean([z["optima"] for z in zeilen])), "optima_max": max(z["optima"] for z in zeilen),
        "ein_optimum": sum(z["optima"] == 1 for z in zeilen),
        "erfolg_mittel": float(np.mean(erfolg)), "erfolg_min": min(erfolg), "erfolg_max": max(erfolg),
        "erfolg_unter_halb": sum(e < 0.5 for e in erfolg), "groesstes_ist_global": sum(z["groesstes_ist_global"] for z in zeilen),
        "schritte_mittel": float(np.mean([z["schritte_mittel"] for z in zeilen])), "schritte_max": max(z["schritte_max"] for z in zeilen),
        "kosten_abstieg": float(np.mean([z["kosten_abstieg"] for z in zeilen])),
        "gleichstand_instanzen": sum(z["gleichstaende"] > 0 for z in zeilen),
    }
    if zeilen and zeilen[0]["erfolg_zufall"] is not None:
        diff = [z["erfolg_zufall"] - z["erfolg"] for z in zeilen]
        out.update({
            "zufall_mittel": float(np.mean([z["erfolg_zufall"] for z in zeilen])), "diff_mittel": float(np.mean(diff)), "diff_min": min(diff), "diff_max": max(diff),
            "zufall_schlechter": sum(d < -C.NULL for d in diff), "zufall_besser": sum(d > C.NULL for d in diff), "zufall_gleich": sum(abs(d) <= C.NULL for d in diff),
        })
    return out


def nk_eine(n: int, k: int, idx: int, mit_regel: bool = False) -> dict:
    """Eine NK-Landschaft: Analyse plus Höhe je Gipfel, Rangkorrelation Höhe gegen Gebietsgröße, Anteil der zehn größten Gebiete."""
    kosten, tabelle, fitness = S.nk_landschaft(n, k, idx)
    a = analyse(kosten, tabelle, mit_regel)
    a["hoehen"] = fitness[a["optima"]]
    a["spearman"] = G.spearman(a["hoehen"], a["groessen"]) if a["zahl_optima"] >= 3 else None
    a["top10"] = float(np.sort(a["groessen"])[::-1][:10].sum() / a["zustaende"])
    return a


def nk_viele(n: int, k: int, start: int, instanzen: int, mit_regel: bool = False, ks=C.K_STICHPROBE) -> dict:
    zeilen = []
    for i in range(instanzen):
        a = nk_eine(n, k, start + i, mit_regel)
        zeilen.append({
            "idx": start + i, "optima": a["zahl_optima"], "erfolg": a["erfolg"], "groesstes": a["groesstes"], "effektiv": a["effektiv"], "top10": a["top10"],
            "spearman": a["spearman"], "kosten_abstieg": a["kosten_abstieg"], "erfolg_zufall": a.get("erfolg_zufall"),
            "gefunden": [G.erwartete_verschiedene(a["groessen"], kk) / a["zahl_optima"] for kk in ks],
        })
    return zusammenfassung_nk(n, k, zeilen, ks)


def zusammenfassung_nk(n: int, k: int, zeilen: list, ks=C.K_STICHPROBE) -> dict:
    erfolg = [z["erfolg"] for z in zeilen]
    sp = [z["spearman"] for z in zeilen if z["spearman"] is not None]
    out = {
        "n": n, "k": k, "zeilen": zeilen, "instanzen": len(zeilen), "zustaende": 2 ** n, "erwartung_voll": 2 ** n / (n + 1),
        "optima_mittel": float(np.mean([z["optima"] for z in zeilen])), "optima_min": min(z["optima"] for z in zeilen), "optima_max": max(z["optima"] for z in zeilen),
        "erfolg_mittel": float(np.mean(erfolg)), "erfolg_min": min(erfolg), "erfolg_max": max(erfolg),
        "groesstes_mittel": float(np.mean([z["groesstes"] for z in zeilen])), "effektiv_mittel": float(np.mean([z["effektiv"] for z in zeilen])),
        "top10_mittel": float(np.mean([z["top10"] for z in zeilen])), "spearman_mittel": float(np.mean(sp)) if sp else None, "spearman_zahl": len(sp),
        "kosten_abstieg": float(np.mean([z["kosten_abstieg"] for z in zeilen])),
        "ks": list(ks), "gefunden_mittel": [float(np.mean([z["gefunden"][j] for z in zeilen])) for j in range(len(ks))],
    }
    if zeilen and zeilen[0]["erfolg_zufall"] is not None:
        diff = [z["erfolg_zufall"] - z["erfolg"] for z in zeilen]
        out.update({
            "zufall_mittel": float(np.mean([z["erfolg_zufall"] for z in zeilen])), "diff_mittel": float(np.mean(diff)), "diff_min": min(diff), "diff_max": max(diff),
            "zufall_schlechter": sum(d < -C.NULL for d in diff), "zufall_besser": sum(d > C.NULL for d in diff), "zufall_gleich": sum(abs(d) <= C.NULL for d in diff),
        })
    return out


# --------------------------------------------------------------------------------------------------------------------- Stichproben


def stichprobe_nk(endpunkt: np.ndarray, k: int, wiederholungen: int, seed: int) -> dict:
    """`wiederholungen` Stichproben von je k gleichverteilten Starts auf einer aufgezählten Landschaft: gefundene verschiedene Optima und Chao 1."""
    starts = (RB.u64_block([B.lauf_seed(seed, C.VERFAHREN_STICHPROBE, w) for w in range(wiederholungen)], k) % np.uint64(len(endpunkt))).astype(np.int64)
    gefunden, chao = [], []
    for zeile in endpunkt[starts]:
        _, zahl = np.unique(zeile, return_counts=True)
        gefunden.append(len(zahl))
        chao.append(G.chao1(zahl))
    return {"k": k, "wiederholungen": wiederholungen, "gefunden_mittel": float(np.mean(gefunden)), "gefunden_min": int(min(gefunden)), "gefunden_max": int(max(gefunden)),
            "chao_mittel": float(np.mean(chao)), "chao_min": float(min(chao)), "chao_max": float(max(chao))}


def stichprobe_route(n: int, familie: str, idx: int, abstiege: int, referenz=None) -> dict:
    """`abstiege` steilste 2-opt-Abstiege von Zufallstouren (nicht aufgezählt). Erfolg = Anteil, der die Referenzlänge erreicht.

    Ohne `referenz` gilt die beste in dieser Stichprobe gefundene Tour (beste bekannte Tour, NICHT bewiesen optimal)."""
    d = np.array(S.route_abstaende(familie, n, idx))
    laengen, schluessel, schritte, verschiedene = [], [], [], []
    gesehen = set()
    for a in range(abstiege):
        rng = R.SplitMix64(B.lauf_seed(idx, C.VERFAHREN_ROUTE, a))
        tour = list(range(n))
        rng.shuffle(tour)
        t, laenge, s = G.abstieg_2opt(d, np.array(tour))
        laengen.append(laenge)
        schritte.append(s)
        gesehen.add(tuple(t.tolist()))
        schluessel.append(tuple(t.tolist()))
        verschiedene.append(len(gesehen))
    beste = min(laengen)
    ziel = beste if referenz is None else referenz
    treffer = sum(not G.strikt_besser(ziel, x) for x in laengen)
    zaehlung = collections.Counter(schluessel)
    nachbarn = n * (n - 3) // 2
    return {
        "n": n, "familie": familie, "idx": idx, "abstiege": abstiege, "beste": beste, "referenz": ziel, "bewiesen": referenz is not None,
        "treffer": int(treffer), "erfolg": treffer / abstiege, "verschiedene": len(gesehen), "verlauf": verschiedene,
        "chao": G.chao1(list(zaehlung.values())),
        "kosten_abstieg": float(np.mean([1 + (s + 1) * nachbarn for s in schritte])), "schritte_mittel": float(np.mean(schritte)), "nachbarn": nachbarn,
    }


# --------------------------------------------------------------------------------------------------------------------- eingefrorene Messung


def lade_messung() -> dict:
    return json.loads(MESSUNG_PFAD.read_text(encoding="utf-8"))


def tabelle_route(m: dict) -> str:
    kopf = ("| n | Instanzen je Messreihe | lokale Optima (Mittel) | größte Zahl | Erfolg (Mittel) | kleinster Erfolg | Instanzen mit Erfolg unter 0,5 | "
            "globales Optimum hat das größte Gebiet | Auswertungen je Abstieg |\n|---|---|---|---|---|---|---|---|---|\n")
    zeilen = []
    for a, b in zip(m["route"]["reihen"]["A"], m["route"]["reihen"]["B"]):
        zeilen.append(
            f"| {a['n']} | {a['instanzen']} | {band(a['optima_mittel'], b['optima_mittel'], 2)} | {max(a['optima_max'], b['optima_max'])} | "
            f"{band(a['erfolg_mittel'], b['erfolg_mittel'], 3)} | {band(a['erfolg_min'], b['erfolg_min'], 3)} | {a['erfolg_unter_halb']} und {b['erfolg_unter_halb']} | "
            f"{a['groesstes_ist_global']} und {b['groesstes_ist_global']} von {a['instanzen']} | {band(a['kosten_abstieg'], b['kosten_abstieg'], 0)} |"
        )
    return kopf + "\n".join(zeilen)


def tabelle_route_regel(m: dict) -> str:
    kopf = ("| n | Erfolg steilster Abstieg | Erfolg zufällig verbessernd | Differenz (Mittel) | zufällig verbessernd schlechter / gleich / besser (Instanzen, Messreihe A; B) |\n"
            "|---|---|---|---|---|\n")
    zeilen = []
    for a, b in zip(m["route"]["reihen"]["A"], m["route"]["reihen"]["B"]):
        zeilen.append(
            f"| {a['n']} | {band(a['erfolg_mittel'], b['erfolg_mittel'], 3)} | {band(a['zufall_mittel'], b['zufall_mittel'], 3)} | {band(a['diff_mittel'], b['diff_mittel'], 3)} | "
            f"{a['zufall_schlechter']} / {a['zufall_gleich']} / {a['zufall_besser']}; {b['zufall_schlechter']} / {b['zufall_gleich']} / {b['zufall_besser']} |"
        )
    return kopf + "\n".join(zeilen)


def tabelle_route_stichprobe(m: dict) -> str:
    kopf = ("| n | Familie | Instanzen | Abstiege je Instanz | Referenz | Erfolg (Mittel) | verschiedene Endpunkte (Mittel) | Auswertungen je Abstieg |\n"
            "|---|---|---|---|---|---|---|---|\n")
    zeilen = []
    for a, b in zip(m["route_stichprobe"]["reihen"]["A"], m["route_stichprobe"]["reihen"]["B"]):
        ref = "Bellman-Held-Karp (bewiesen)" if a["bewiesen"] else "beste bekannte Tour (nicht bewiesen)"
        zeilen.append(
            f"| {a['n']} | {S.FAMILIEN_TEXT[a['familie']]} | {a['instanzen']} | {a['abstiege']} | {ref} | {band(a['erfolg_mittel'], b['erfolg_mittel'], 3)} | "
            f"{band(a['verschiedene_mittel'], b['verschiedene_mittel'], 0)} | {band(a['kosten_abstieg'], b['kosten_abstieg'], 0)} |"
        )
    return kopf + "\n".join(zeilen)


def tabelle_nk(m: dict) -> str:
    kopf = ("| K | lokale Optima (Mittel) | Erfolg (Mittel) | Erfolg kleinster bis größter | größtes Gebiet | zehn größte Gebiete | effektive Zahl | Spearman Höhe gegen Größe |\n"
            "|---|---|---|---|---|---|---|---|\n")
    zeilen = []
    for a, b in zip(m["nk"]["reihen"]["A"], m["nk"]["reihen"]["B"]):
        zeilen.append(
            f"| {a['k']} | {band(a['optima_mittel'], b['optima_mittel'], 1)} | {band(a['erfolg_mittel'], b['erfolg_mittel'], 4)} | "
            f"{de(min(a['erfolg_min'], b['erfolg_min']), 4)} bis {de(max(a['erfolg_max'], b['erfolg_max']), 4)} | {band(a['groesstes_mittel'], b['groesstes_mittel'], 3)} | "
            f"{band(a['top10_mittel'], b['top10_mittel'], 3)} | {band(a['effektiv_mittel'], b['effektiv_mittel'], 1)} | {band(a['spearman_mittel'], b['spearman_mittel'], 2)} |"
        )
    return kopf + "\n".join(zeilen)


def tabelle_nk_gefunden(m: dict) -> str:
    ks = m["nk"]["reihen"]["A"][0]["ks"]
    kopf = "| K | " + " | ".join(f"nach {k} Abstiegen" for k in ks) + " |\n|---|" + "---|" * len(ks) + "\n"
    zeilen = []
    for a, b in zip(m["nk"]["reihen"]["A"], m["nk"]["reihen"]["B"]):
        zeilen.append(f"| {a['k']} | " + " | ".join(band(100 * x, 100 * y, 1) + " %" for x, y in zip(a["gefunden_mittel"], b["gefunden_mittel"])) + " |")
    return kopf + "\n".join(zeilen)


def tabelle_nk_regel(m: dict) -> str:
    kopf = ("| K | Erfolg steilster Anstieg | Erfolg zufällig verbessernd | Differenz (Mittel) | zufällig verbessernd schlechter / gleich / besser (von 30, Messreihe A; B) |\n"
            "|---|---|---|---|---|\n")
    zeilen = []
    for a, b in zip(m["nk"]["reihen"]["A"], m["nk"]["reihen"]["B"]):
        zeilen.append(
            f"| {a['k']} | {band(a['erfolg_mittel'], b['erfolg_mittel'], 4)} | {band(a['zufall_mittel'], b['zufall_mittel'], 4)} | {band(a['diff_mittel'], b['diff_mittel'], 4)} | "
            f"{a['zufall_schlechter']} / {a['zufall_gleich']} / {a['zufall_besser']}; {b['zufall_schlechter']} / {b['zufall_gleich']} / {b['zufall_besser']} |"
        )
    return kopf + "\n".join(zeilen)


def tabelle_chao(m: dict) -> str:
    kopf = ("| K | Abstiege k | wahre Zahl der Optima (Mittel) | gefunden (Mittel) | Chao 1 (Mittel) | Chao 1 durch wahre Zahl, kleinstes bis größtes Instanzmittel |\n"
            "|---|---|---|---|---|---|\n")
    zeilen = []
    for a, b in zip(m["chao"]["reihen"]["A"], m["chao"]["reihen"]["B"]):
        zeilen.append(
            f"| {a['k']} | {a['abstiege']} | {band(a['wahr_mittel'], b['wahr_mittel'], 1)} | {band(a['gefunden_mittel'], b['gefunden_mittel'], 1)} | "
            f"{band(a['chao_mittel'], b['chao_mittel'], 1)} | {de(min(a['verh_min'], b['verh_min']), 2)} bis {de(max(a['verh_max'], b['verh_max']), 2)} |"
        )
    return kopf + "\n".join(zeilen)


# --------------------------------------------------------------------------------------------------------------------- Verdikte


def verdict_abstieg(a: dict, namen: list, start: int, regel: str, groesser_besser: bool, werte) -> tuple[str, str]:
    """Experiment 1: ein Abstieg und sein Einzugsgebiet auf einem Handbeispiel. `a` ist `analyse(..., mit_regel=True)`."""
    weg = pfad(a["zeiger"], start)
    ende = weg[-1]
    groesse = int(a["groessen"][list(a["optima"]).index(ende)])
    wort = "Anstieg" if groesser_besser else "Abstieg"
    ziel = "das beste" if a["global"][ende] else "nicht das beste"
    teile = " und ".join(str(int(g)) for g in sorted(a["groessen"], reverse=True))
    kopf = (f"Der steilste {wort} von Zustand {namen[start]} führt in {len(weg) - 1} Schritten zum lokalen Optimum {namen[ende]} (Wert {de(float(werte[ende]), 0)}, {ziel}); "
            f"dessen Einzugsgebiet hat {groesse} von {a['zustaende']} Starts. ")
    if a["zahl_optima"] == 1:
        return "success", kopf + "Diese Landschaft hat **ein** lokales Optimum: jeder Start erreicht es, der Erfolg ist **1** bei beiden Regeln."
    mitte = f"Die Landschaft hat {a['zahl_optima']} lokale Optima mit Gebieten von {teile} Starts; Erfolg des steilsten {wort}s **{de(a['erfolg'], 3)}**, effektive Zahl der Optima {de(a['effektiv'], 2)}. "
    if regel == C.REGELN[1]:
        return "info", kopf + mitte + (f"Mit der Regel „zufällig verbessernd“ erreicht dieser Start das Beste mit Wahrscheinlichkeit {de(float(a['p_zufall'][start]), 3)}, "
                                       f"im Mittel über alle Starts **{de(a['erfolg_zufall'], 3)}**: dieselben Optima, andere Gebiete.")
    return "info", kopf + mitte + f"Zum Vergleich die Regel „zufällig verbessernd“: Erfolg {de(a['erfolg_zufall'], 3)}."


def verdict_route(r: dict) -> tuple[str, str]:
    """Experiment 2: Zahl der Optima und Schwankung des Erfolgs über aufgezählte Rundtour-Instanzen. `r` ist `route_viele`."""
    kopf = (f"n = {r['n']}, {r['instanzen']} Instanzen aus {r['familien']} Familien, alle {r['touren']} Touren als Start, steilster 2-opt-Abstieg: "
            f"im Mittel **{de(r['optima_mittel'], 2)}** lokale Optima (höchstens {r['optima_max']}; {r['ein_optimum']} Instanzen haben genau eines), "
            f"Erfolg im Mittel **{de(r['erfolg_mittel'], 3)}**, von {de(r['erfolg_min'], 3)} bis {de(r['erfolg_max'], 3)}. "
            f"In {r['groesstes_ist_global']} von {r['instanzen']} Instanzen hat das globale Optimum das größte Einzugsgebiet "
            f"(bei den {r['ein_optimum']} Instanzen mit nur einem Optimum gilt das von selbst). ")
    schluss = (f"Die exakte Autokorrelation ist in allen diesen Instanzen dieselbe Zahl ({de(r['rho1'], 4)}): sie hängt bei der Rundtour nur von n ab "
               "und sieht diese Unterschiede nicht.")
    if r["erfolg_max"] - r["erfolg_min"] < C.NULL:
        return "info", kopf + "In dieser Stichprobe ist der Erfolg in allen Instanzen gleich. " + schluss
    return "info", kopf + schluss


def verdict_route_stichprobe(s: dict) -> tuple[str, str]:
    """Experiment 3: Stichprobe steilster Abstiege auf einer großen Rundtour. `s` ist `stichprobe_route`."""
    ref = "die bewiesen kürzeste Tour" if s["bewiesen"] else "die beste in dieser Stichprobe gefundene Tour (beste bekannte Tour, nicht bewiesen optimal)"
    kopf = (f"n = {s['n']}, {S.FAMILIEN_TEXT[s['familie']]}, eine Instanz, {s['abstiege']} steilste Abstiege von Zufallstouren: {s['treffer']} erreichen {ref}, "
            f"das sind **{pz(s['erfolg'])}**. {s['verschiedene']} verschiedene Endpunkte; ein Abstieg kostet im Mittel {de(s['kosten_abstieg'], 0)} Auswertungen (voll gezählt). ")
    if s["verschiedene"] >= C.SAETTIGUNG * s["abstiege"]:
        return "warning", kopf + (f"Fast jeder Abstieg endet woanders ({s['verschiedene']} von {s['abstiege']}): die Stichprobe ist **gesättigt**, die Zahl der Optima ist "
                                  "damit nur eine Untergrenze, und der gemessene Erfolg sagt wenig (die beste Tour wurde nur einmal oder wenige Male gefunden).")
    if not s["bewiesen"]:
        return "info", kopf + "Ist die beste bekannte Tour nicht die kürzeste, dann ist der wahre Erfolg kleiner als dieser Anteil. Die Zahl der Endpunkte ist eine Untergrenze für die Zahl der Optima."
    return "info", kopf + "Die Zahl der Endpunkte ist eine Untergrenze für die Zahl der Optima."


def verdict_nk(a: dict, n: int, k: int, v: dict) -> tuple[str, str]:
    """Experiment 4: Verteilung der Einzugsgebiete einer NK-Landschaft (`a` aus `nk_eine`) und Zahl der Optima über Instanzen (`v` aus `nk_viele`)."""
    kopf = (f"N = {n}, K = {k}, diese Landschaft: **{a['zahl_optima']}** Einzugsgebiete auf {a['zustaende']} Starts; das größte hat {pz(a['groesstes'])} der Starts, "
            f"die zehn größten zusammen {pz(a['top10'])}; Erfolg des steilsten Anstiegs **{pz(a['erfolg'], 2)}**, effektive Zahl {de(a['effektiv'], 1)}. ")
    if a["spearman"] is not None:
        kopf += f"Rangkorrelation zwischen Höhe des Gipfels und Größe seines Gebiets: {de(a['spearman'], 2)}. "
    schluss = (f"Über {v['instanzen']} Landschaften gleichen K: {v['optima_min']} bis {v['optima_max']} Optima (Mittel {de(v['optima_mittel'], 1)}), "
               f"Erfolg {pz(v['erfolg_min'], 2)} bis {pz(v['erfolg_max'], 2)}: K legt beides nur im Mittel fest.")
    if a["zahl_optima"] == 1:
        return "success", kopf + "Es gibt nur ein Optimum, jeder Anstieg findet es. " + schluss
    if k == n - 1:
        schluss += f" Bei K = N − 1 ist die erwartete Zahl der Optima 2^N/(N+1) = {de(v['erwartung_voll'], 1)}."
    return "info", kopf + schluss


def verdict_chao(a: dict, st: dict) -> tuple[str, str]:
    """Experiment 5: Stichprobe gegen Aufzählung auf einer NK-Landschaft (`a` aus `nk_eine`, `st` aus `stichprobe_nk`)."""
    wahr, k = a["zahl_optima"], st["k"]
    erwartet = G.erwartete_verschiedene(a["groessen"], k)
    kopf = (f"{k} Abstiege von Zufallsstarts, {st['wiederholungen']} Wiederholungen: gefunden im Mittel {de(st['gefunden_mittel'], 1)} der {wahr} Optima "
            f"(exakte Erwartung {de(erwartet, 1)}, das sind {pz(erwartet / wahr)}); die gefundenen Gebiete decken erwartet {pz(G.erwartete_deckung(a['groessen'], k))} der Starts. "
            f"Chao 1 schätzt im Mittel {de(st['chao_mittel'], 1)}, das {de(st['chao_mittel'] / wahr, 2)}-Fache der wahren Zahl. ")
    if st["chao_mittel"] < C.CHAO_NAH * wahr:
        return "warning", kopf + f"Die Schätzung liegt unter {de(C.CHAO_NAH, 1)} der wahren Zahl: Die Zahl verschiedener Endpunkte ist eine **Untergrenze**, auch Chao 1 liegt hier im Mittel darunter (einzelne Stichproben können die wahre Zahl überschreiten)."
    return "info", kopf + f"Bei dieser Stichprobengröße liegt Chao 1 im Mittel mindestens bei {de(C.CHAO_NAH, 1)} der wahren Zahl; die gefundene Zahl bleibt eine Untergrenze."


def verdict_regel(r: dict) -> tuple[str, str]:
    """Experiment 6: Erfolg beider Regeln über aufgezählte Rundtour-Instanzen. `r` ist `route_viele(..., mit_regel=True)`."""
    kopf = (f"n = {r['n']}, {r['instanzen']} Instanzen: Erfolg steilster Abstieg im Mittel {de(r['erfolg_mittel'], 3)}, zufällig verbessernd {de(r['zufall_mittel'], 3)} "
            f"(Differenz {de(r['diff_mittel'], 3)}, je Instanz von {de(r['diff_min'], 3)} bis {de(r['diff_max'], 3)}). "
            f"Zufällig verbessernd ist in {r['zufall_schlechter']} Instanzen schlechter, in {r['zufall_gleich']} gleich und in {r['zufall_besser']} besser. ")
    if r["zufall_schlechter"] == 0 and r["zufall_besser"] == 0:
        return "info", kopf + "In dieser Stichprobe hat jede Instanz nur ein Optimum: dann erreichen beide Regeln es immer, die Regel macht keinen Unterschied."
    return "info", kopf + "Dieselben lokalen Optima, dasselbe globale Optimum, andere Einzugsgebiete: der Erfolg ist eine Eigenschaft von Landschaft **und** Regel."

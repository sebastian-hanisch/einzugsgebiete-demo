"""Erzeugt `ezg_messung.json`: die eingefrorene Messung, aus der README und App ihre Zahlen nehmen.

Aufruf (im Demo-Ordner):  python tools/ezg_make_messung.py                    schreibt die Datei (mehrere Minuten)
                          python tools/ezg_make_messung.py --check            rechnet alles neu und vergleicht (Gleitkomma relativ 1e-9)
                          python tools/ezg_make_messung.py --teil nk          nur einen Teil (route, route_stichprobe, nk, chao)

Jeder Teil läuft mit zwei getrennten Sätzen von Instanzen („A“ ab laufender Nummer 0, „B“ ab 1000); README und App nennen beide als Band.
Abstiegsregel: steilster Abstieg von jedem Start bzw. von Zufallsstarts; Zählweise „voll“. Zähleinheiten: Instanz, Start, Auswertung."""

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

import ezg_constants as C  # noqa: E402
import ezg_evaluation as ev  # noqa: E402
import ezg_scenario as S  # noqa: E402

STAND = "2026-11-21"
REIHEN = {"A": 0, "B": 1000}
ROUTE_N = ((7, 30), (8, 30), (9, 30), (10, 10))                  # (n, Instanzen je Familie)
STICHPROBE = ((12, 5, 2000, True), (13, 5, 2000, True), (30, 5, 2000, False), (50, 4, 500, False))   # (n, Instanzen je Familie, Abstiege, Held-Karp)
NK_N, NK_K, NK_INSTANZEN = 16, (1, 2, 4, 8, 15), 30
CHAO_K, CHAO_ABSTIEGE, CHAO_INSTANZEN = (4, 8), (100, 1000), 20
TEILE = ("route", "route_stichprobe", "nk", "chao")
OHNE_ZEILEN = ("zeilen",)


def _ohne_zeilen(d: dict) -> dict:
    return {k: v for k, v in d.items() if k not in OHNE_ZEILEN}


def route() -> dict:
    reihen = {}
    for name, start in REIHEN.items():
        zeilen = []
        for n, je in ROUTE_N:
            r = ev.route_viele(n, je, start)
            eintrag = _ohne_zeilen(r)
            eintrag["je_familie"] = {f: float(np.mean([z["erfolg"] for z in r["zeilen"] if z["familie"] == f])) for f in S.FAMILIEN}
            eintrag["optima_haeufigkeit"] = {str(o): sum(z["optima"] == o for z in r["zeilen"]) for o in sorted({z["optima"] for z in r["zeilen"]})}
            zeilen.append(eintrag)
        reihen[name] = zeilen
    return {"quelle": "tools/ezg_make_messung.py, Teil route: alle (n-1)!/2 Touren je Instanz als Start, steilster 2-opt-Abstieg und zufällig verbessernd (exakt)",
            "stand": STAND, "familien": list(S.FAMILIEN), "reihen": reihen}


def route_stichprobe() -> dict:
    reihen = {}
    for name, start in REIHEN.items():
        zeilen = []
        for n, je, abstiege, bewiesen in STICHPROBE:
            for familie in S.FAMILIEN:
                stich = []
                for i in range(je):
                    referenz = S.held_karp(S.route_abstaende(familie, n, start + i)) if bewiesen else None
                    stich.append(ev.stichprobe_route(n, familie, start + i, abstiege, referenz))
                zeilen.append({
                    "n": n, "familie": familie, "instanzen": je, "abstiege": abstiege, "bewiesen": bewiesen,
                    "erfolg_mittel": float(np.mean([s["erfolg"] for s in stich])), "erfolg_min": min(s["erfolg"] for s in stich), "erfolg_max": max(s["erfolg"] for s in stich),
                    "verschiedene_mittel": float(np.mean([s["verschiedene"] for s in stich])), "verschiedene_min": min(s["verschiedene"] for s in stich),
                    "verschiedene_max": max(s["verschiedene"] for s in stich), "kosten_abstieg": float(np.mean([s["kosten_abstieg"] for s in stich])),
                    "beste_gleich_referenz": sum(abs(s["beste"] - s["referenz"]) <= 1e-9 * s["referenz"] for s in stich),
                })
        reihen[name] = zeilen
    return {"quelle": "tools/ezg_make_messung.py, Teil route_stichprobe: steilste 2-opt-Abstiege von Zufallstouren; Referenz Bellman-Held-Karp (n = 12, 13) "
                      "bzw. beste Tour der Stichprobe (n = 30, 50; nicht bewiesen optimal)", "stand": STAND, "reihen": reihen}


def nk() -> dict:
    reihen = {}
    for name, start in REIHEN.items():
        reihen[name] = [_ohne_zeilen(ev.nk_viele(NK_N, k, start, NK_INSTANZEN, mit_regel=True)) for k in NK_K]
    return {"quelle": "tools/ezg_make_messung.py, Teil nk: alle 2^16 Zustände je Landschaft als Start, steilster Anstieg und zufällig verbessernd (exakt)",
            "stand": STAND, "n": NK_N, "instanzen": NK_INSTANZEN, "reihen": reihen}


def chao() -> dict:
    reihen = {}
    for name, start in REIHEN.items():
        zeilen = []
        for k in CHAO_K:
            landschaften = [ev.nk_eine(NK_N, k, start + i) for i in range(CHAO_INSTANZEN)]
            for abstiege in CHAO_ABSTIEGE:
                st = [ev.stichprobe_nk(a["endpunkt"], abstiege, C.WIEDERHOLUNGEN, start + i) for i, a in enumerate(landschaften)]
                verh = [s["chao_mittel"] / a["zahl_optima"] for s, a in zip(st, landschaften)]
                zeilen.append({
                    "k": k, "abstiege": abstiege, "instanzen": CHAO_INSTANZEN, "wiederholungen": C.WIEDERHOLUNGEN,
                    "wahr_mittel": float(np.mean([a["zahl_optima"] for a in landschaften])), "gefunden_mittel": float(np.mean([s["gefunden_mittel"] for s in st])),
                    "chao_mittel": float(np.mean([s["chao_mittel"] for s in st])), "verh_min": min(verh), "verh_max": max(verh), "verh_mittel": float(np.mean(verh)),
                })
        reihen[name] = zeilen
    return {"quelle": "tools/ezg_make_messung.py, Teil chao: Stichproben von Zufallsstarts auf aufgezählten NK-Landschaften (N = 16), Chao 1 gegen die wahre Zahl",
            "stand": STAND, "reihen": reihen}


def gleich(a, b, pfad="") -> list:
    """Rekursiver Vergleich: Gleitkomma relativ 1e-9 (absolut 1e-12), alles andere exakt. Rückgabe: Liste der Abweichungen."""
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return [f"{pfad}: Schlüssel verschieden"]
        return [x for k in a for x in gleich(a[k], b[k], f"{pfad}/{k}")]
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{pfad}: Länge verschieden"]
        return [x for i, (p, q) in enumerate(zip(a, b)) for x in gleich(p, q, f"{pfad}[{i}]")]
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None or not math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12):
            return [f"{pfad}: {a} gegen {b}"]
        return []
    return [] if a == b else [f"{pfad}: {a} gegen {b}"]


def main(argv) -> int:
    ziel = ROOT / "ezg_messung.json"
    teile = TEILE
    if "--teil" in argv:
        teile = (argv[argv.index("--teil") + 1],)
    alt = json.loads(ziel.read_text(encoding="utf-8")) if ziel.exists() else {}
    neu = dict(alt)
    neu["hinweis"] = ("Eingefrorene Messung der Demo einzugsgebiete-demo. Alle Instanzen sind erfunden (SplitMix64). "
                      "Reihen A und B: getrennte Instanzen (laufende Nummern ab 0 bzw. ab 1000).")
    neu["skript"] = "tools/ezg_make_messung.py"
    for teil in teile:
        t0 = time.time()
        neu[teil] = json.loads(json.dumps(globals()[teil]()))       # einmal durch JSON: dieselben Typen wie in der Datei
        print(f"{teil}: {time.time() - t0:.1f} s", flush=True)
    if "--check" in argv:
        fehler = [x for teil in teile for x in gleich(alt.get(teil), neu[teil], teil)]
        for x in fehler[:20]:
            print("ABWEICHUNG", x)
        print(f"GESAMT: {len(teile)} Teile geprüft, {len(fehler)} Abweichungen")
        return 1 if fehler else 0
    ziel.write_text(json.dumps(neu, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("geschrieben:", ziel)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Abstiege und Einzugsgebiete auf einer vollständig aufgezählten Landschaft.

Eine Landschaft ist hier: `kosten` (ein Wert je Zustand, KLEINER ist besser; beim NK-Modell die negative Fitness) und `tabelle`
(Zustände × Nachbarn: Nummern der Nachbarn in fester Reihenfolge).

* Steilster Abstieg: zum besten Nachbarn, solange er strikt besser ist; Gleichstand unter den besten: der erste in der festen Reihenfolge.
* Lokales Optimum: kein Nachbar ist strikt besser. Einzugsgebiet: alle Starts, deren steilster Abstieg dort endet (jeder Zustand ist ein Start).
* Zufällig verbessernd: gleichverteilt unter den strikt besseren Nachbarn; das Gebiet wird zu einer Wahrscheinlichkeit je Start.
* Zählweise „voll“ (wie im Kopf von `ezg_basis.py`): die Bewertung der Startlösung zählt 1, dazu bewertet jeder Schritt alle M Nachbarn, auch der
  letzte, der keinen besseren findet: 1 + (Schritte + 1) · M Auswertungen."""

import numpy as np

TOL = 1e-12   # relative Toleranz für „strikt besser“


def strikt_besser(a, b):
    """a ist strikt kleiner als b (relative Toleranz TOL, mindestens absolut TOL)."""
    return a < b - TOL * np.maximum(1.0, np.abs(b))


def bester_nachbar(kosten: np.ndarray, tabelle: np.ndarray) -> np.ndarray:
    """Zeiger je Zustand: der beste Nachbar, falls er strikt besser ist, sonst der Zustand selbst (lokales Optimum)."""
    nachbar_kosten = kosten[tabelle]
    spalte = np.argmin(nachbar_kosten, axis=1)                        # bei Gleichstand der erste in fester Reihenfolge
    zeilen = np.arange(len(kosten))
    bester = tabelle[zeilen, spalte]
    return np.where(strikt_besser(nachbar_kosten[zeilen, spalte], kosten), bester, zeilen)


def gleichstaende(kosten: np.ndarray, tabelle: np.ndarray) -> int:
    """Zahl der Zustände, deren zwei beste Nachbarn (bis auf die Toleranz) gleich gut sind: dort entscheidet die feste Reihenfolge."""
    if tabelle.shape[1] < 2:
        return 0
    zwei = np.partition(kosten[tabelle], 1, axis=1)[:, :2]
    return int(np.sum(~strikt_besser(zwei[:, 0], zwei[:, 1])))


def abstiege(zeiger: np.ndarray):
    """Endpunkt und Zahl der Schritte des steilsten Abstiegs von jedem Zustand. Alle Starts rücken gleichzeitig je Runde einen Schritt vor."""
    ziel = np.arange(len(zeiger))
    schritte = np.zeros(len(zeiger), dtype=np.int64)
    while True:
        weiter = zeiger[ziel]
        bewegt = weiter != ziel
        if not bewegt.any():
            return ziel, schritte
        schritte += bewegt
        ziel = weiter


def gebiete(endpunkt: np.ndarray):
    """Lokale Optima (aufsteigend nach Nummer) und die Größe ihrer Einzugsgebiete."""
    optima, groessen = np.unique(endpunkt, return_counts=True)
    return optima, groessen


def globale_maske(kosten: np.ndarray) -> np.ndarray:
    """Zustände, deren Wert (bis auf die Toleranz) der beste ist."""
    return ~strikt_besser(kosten.min(), kosten)


def erfolg(kosten: np.ndarray, endpunkt: np.ndarray) -> float:
    """Anteil aller Starts, deren steilster Abstieg in einem globalen Optimum endet."""
    return float(np.mean(globale_maske(kosten)[endpunkt]))


def effektive_zahl(groessen) -> float:
    """1 / Summe p², p = Anteil der Starts je Gebiet."""
    p = np.asarray(groessen, dtype=float) / float(np.sum(groessen))
    return float(1.0 / np.sum(p * p))


def kosten_je_abstieg(schritte: np.ndarray, nachbarn: int) -> float:
    """Mittlere Auswertungen je steilstem Abstieg, voll gezählt: 1 für die Startlösung plus (Schritte + 1) · M, gemittelt über alle Starts."""
    return float(1.0 + np.mean(schritte + 1.0) * nachbarn)


def treffer_zufaellig(kosten: np.ndarray, tabelle: np.ndarray) -> np.ndarray:
    """Regel „zufällig verbessernd“: Wahrscheinlichkeit je Start, in einem globalen Optimum zu enden (exakt, ohne Würfeln).

    P(x) = 1 für ein globales Optimum, 0 für ein anderes lokales Optimum, sonst das Mittel von P über die strikt besseren Nachbarn.
    Weil jeder Schritt strikt verbessert, steht die Rechnung nach so vielen Runden fest, wie der längste verbessernde Weg lang ist."""
    nachbar_kosten = kosten[tabelle]
    besser = strikt_besser(nachbar_kosten, kosten[:, None])
    anzahl = besser.sum(axis=1)
    lokal = anzahl == 0
    p = np.where(lokal & globale_maske(kosten), 1.0, 0.0)
    teiler = np.maximum(anzahl, 1)
    for _ in range(len(kosten)):
        neu = np.where(lokal, p, (p[tabelle] * besser).sum(axis=1) / teiler)
        if np.array_equal(neu, p):
            return neu
        p = neu
    raise RuntimeError("Absorptionsrechnung steht nicht fest")


def mindestens_ein_treffer(p: float, k: int) -> float:
    """Wahrscheinlichkeit, dass mindestens einer von k unabhängigen Starts das Beste erreicht: 1 - (1 - p)^k."""
    return 1.0 - (1.0 - p) ** k


def erwartete_verschiedene(groessen, k: int) -> float:
    """Erwartete Zahl verschiedener Optima, die k unabhängige Zufallsstarts finden: Summe über die Gebiete von 1 - (1 - p)^k."""
    p = np.asarray(groessen, dtype=float) / float(np.sum(groessen))
    return float(np.sum(1.0 - (1.0 - p) ** k))


def erwartete_deckung(groessen, k: int) -> float:
    """Erwarteter Anteil des Zustandsraums in den Gebieten, die k Zufallsstarts finden: Summe von p · (1 - (1 - p)^k)."""
    p = np.asarray(groessen, dtype=float) / float(np.sum(groessen))
    return float(np.sum(p * (1.0 - (1.0 - p) ** k)))


def chao1(zaehlungen) -> float:
    """Chao 1: beobachtete Zahl plus f1² / (2·f2) (f1 Einzelfunde, f2 Doppelfunde); ohne Doppelfund f1·(f1 - 1) / 2. Im Mittel eine Untergrenze."""
    z = np.asarray(zaehlungen)
    z = z[z > 0]
    f1, f2 = int(np.sum(z == 1)), int(np.sum(z == 2))
    if f2 > 0:
        return len(z) + f1 * f1 / (2.0 * f2)
    return len(z) + f1 * (f1 - 1) / 2.0


def raenge(werte) -> np.ndarray:
    """Ränge 1 … n, bei gleichen Werten der mittlere Rang."""
    w = np.asarray(werte, dtype=float)
    folge = np.argsort(w, kind="stable")
    r = np.empty(len(w))
    r[folge] = np.arange(1, len(w) + 1)
    einzig, invers, zahl = np.unique(w, return_inverse=True, return_counts=True)
    summe = np.zeros(len(einzig))
    np.add.at(summe, invers, r)
    return (summe / zahl)[invers]


def spearman(a, b):
    """Rangkorrelation nach Spearman (Pearson-Korrelation der Ränge); None, wenn eine Seite konstant ist oder weniger als zwei Werte hat."""
    if len(a) < 2:
        return None
    ra, rb = raenge(a), raenge(b)
    ca, cb = ra - ra.mean(), rb - rb.mean()
    nenner = float(np.sqrt((ca @ ca) * (cb @ cb)))
    return float(ca @ cb) / nenner if nenner > 0 else None


def nk_tabelle(n: int) -> np.ndarray:
    """Nachbartabelle des Bitraums (2^n × n): Spalte b wechselt Bit b."""
    s = np.arange(1 << n, dtype=np.int64)
    return s[:, None] ^ (np.int64(1) << np.arange(n, dtype=np.int64))[None, :]


def abstieg_2opt(d: np.ndarray, tour: np.ndarray):
    """Steilster 2-opt-Abstieg einer einzelnen Tour ohne Aufzählung (für große n). Rückgabe: (Tour in Normalform, Länge, Schritte).

    Je Schritt werden alle n(n-3)/2 Züge bewertet (Positionen i … j umdrehen, 1 <= i < j <= n-1, ohne (1, n-1)), in dieser festen Reihenfolge
    (i aufsteigend, darin j aufsteigend); der beste strikt verbessernde wird ausgeführt."""
    n = len(tour)
    t = np.array(tour, dtype=np.int64)
    ii, jj = np.triu_indices(n, k=1)
    behalten = (ii >= 1) & ~((ii == 1) & (jj == n - 1))
    ii, jj = ii[behalten], jj[behalten]
    schritte = 0
    while True:
        a, b, c, e = t[ii - 1], t[ii], t[jj], t[(jj + 1) % n]
        neu = d[a, c] + d[b, e]
        alt = d[a, b] + d[c, e]
        delta = neu - alt
        m = int(np.argmin(delta))
        if not strikt_besser(neu[m], alt[m]):
            break
        i, j = int(ii[m]), int(jj[m])
        t[i:j + 1] = t[i:j + 1][::-1].copy()
        schritte += 1
    pos0 = int(np.argmax(t == 0))
    t = np.roll(t, -pos0)
    if t[1] > t[-1]:
        t[1:] = t[1:][::-1].copy()
    laenge = float(d[t, np.roll(t, -1)].sum())
    return t, laenge, schritte

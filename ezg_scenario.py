"""Szenario: die Landschaften der Demo. Alle Instanzen sind erfunden (von Hand gesetzt oder Zufallszahlen aus SplitMix64), keine reale Datenquelle.

Eine Landschaft ist ein Paar (kosten, tabelle): kleiner ist besser. Beim Würfel und beim NK-Modell ist die Fitness „größer ist besser“,
die Kosten sind dort die negative Fitness; die Anzeige nennt die Fitness."""

import itertools

import numpy as np

import ezg_basis as B
import ezg_basins as G
import ezg_nk as NK
import ezg_rng as R
import ezg_route as RT

FAMILIEN = B.FAMILIEN
FAMILIEN_TEXT = dict(B.FAMILIEN_TEXT)
FAMILIEN_TEXT["netz"] = "Straßennetz"

# Handbeispiele (ganzzahlig, von Hand gesetzt)
WUERFEL_FITNESS = (1, 2, 3, 8, 4, 5, 7, 6)          # Zustand x = 4·b2 + 2·b1 + b0; Nachbarn: ein Bit wechseln
MATRIX_A = ((0, 5, 3, 2, 8), (5, 0, 2, 8, 9), (3, 2, 0, 2, 9), (2, 8, 2, 0, 1), (8, 9, 9, 1, 0))   # zwei lokale Optima
MATRIX_B = ((0, 2, 8, 5, 3), (2, 0, 2, 9, 1), (8, 2, 0, 7, 8), (5, 9, 7, 0, 3), (3, 1, 8, 3, 0))   # ein lokales Optimum

FAHRZEUGE = ("Würfel von Hand", "Rundtour n = 5, Matrix A", "Rundtour n = 5, Matrix B")


def handlandschaft(fahrzeug: str) -> dict:
    """Die drei Handbeispiele: Kosten, Nachbartabelle, Namen der Zustände, angezeigter Wert und dessen Name."""
    if fahrzeug == FAHRZEUGE[0]:
        fitness = np.array(WUERFEL_FITNESS, dtype=float)
        return {"kosten": -fitness, "tabelle": G.nk_tabelle(3), "namen": [str(s) for s in range(8)], "werte": fitness, "wertname": "Fitness",
                "groesser_besser": True, "wuerfel": True}
    matrix = MATRIX_A if fahrzeug == FAHRZEUGE[1] else MATRIX_B if fahrzeug == FAHRZEUGE[2] else None
    if matrix is None:
        raise ValueError(f"unbekanntes Fahrzeug: {fahrzeug}")
    touren = RT.alle_touren(5)
    laengen = RT.tourlaengen([list(z) for z in matrix], touren)
    namen = ["-".join(str(s) for s in t) for t in touren.tolist()]
    return {"kosten": laengen, "tabelle": RT.nachbar_tabelle(5, "2-opt"), "namen": namen, "werte": laengen, "wertname": "Tourlänge",
            "groesser_besser": False, "wuerfel": False}


def route_abstaende(familie: str, n: int, idx: int) -> list:
    """Abstandsmatrix der Instanz (Familie, n, laufende Nummer) aus der gemeinsamen Basis der Reihe."""
    return B.abstaende(B.rundtour_punkte(R.SplitMix64(B.instanz_seed(familie, n, idx)), familie, n))


def route_landschaft(familie: str, n: int, idx: int):
    """Aufgezählte 2-opt-Landschaft einer Rundtour-Instanz: (Tourlängen, Nachbartabelle)."""
    return RT.tourlaengen(route_abstaende(familie, n, idx), RT.alle_touren(n)), RT.nachbar_tabelle(n, "2-opt")


def nk_landschaft(n: int, k: int, idx: int):
    """Aufgezählte NK-Landschaft: (negative Fitness als Kosten, Nachbartabelle, Fitness)."""
    fitness = NK.fitness_alle(NK.tabellen(n, k, NK.nk_seed(n, k, idx)))
    return -fitness, G.nk_tabelle(n), fitness


def held_karp(d) -> float:
    """Kürzeste Rundtour per Bellman-Held-Karp (dynamische Programmierung über Teilmengen; nicht die 1-Baum-Schranke gleichen Namens).

    Bewiesene Referenz für n bis etwa 13 (Aufwand n² · 2^n). Mit numpy je Teilmengengröße vektorisiert über die Endstädte."""
    dm = np.asarray(d, dtype=float)
    n = len(dm)
    m = n - 1                                          # Städte 1 … n-1 als Bits 0 … m-1
    beste = np.full((1 << m, m), np.inf)
    for j in range(m):
        beste[1 << j, j] = dm[0, j + 1]
    innen = dm[1:, 1:]
    for groesse in range(2, m + 1):
        for teil in itertools.combinations(range(m), groesse):
            maske = sum(1 << j for j in teil)
            idx = list(teil)
            for j in teil:
                vor = maske ^ (1 << j)
                beste[maske, j] = np.min(beste[vor, idx] + innen[idx, j])
    voll = (1 << m) - 1
    return float(np.min(beste[voll, :] + dm[1:, 0]))

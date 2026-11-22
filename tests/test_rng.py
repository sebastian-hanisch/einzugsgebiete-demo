"""Der blockweise Generator liefert bitgleich die Zahlen der skalaren Vorlage; die Stichprobe nutzt genau diese Zahlen."""

import pytest

import ezg_rng as G
import ezg_rngblock as RB
import ezg_basis as B
import ezg_constants as C
import ezg_evaluation as ev
import numpy as np


@pytest.mark.parametrize("seed", [0, 1, 12345, 2 ** 63 + 5, 2 ** 64 - 1])
def test_block_gleich_skalar(seed):
    rng = G.SplitMix64(seed)
    assert RB.u64_block([seed], 200)[0].tolist() == [rng.next_u64() for _ in range(200)]


def test_mehrere_seeds_geben_mehrere_zeilen():
    block = RB.u64_block([3, 4], 5)
    assert block.shape == (2, 5)
    for zeile, seed in zip(block.tolist(), (3, 4)):
        rng = G.SplitMix64(seed)
        assert zeile == [rng.next_u64() for _ in range(5)]


def test_bekannter_wert_von_splitmix64():
    # Referenzwert des Verfahrens für den Zufalls-Seed 0 (erste Ausgabe), unabhängig von beiden Umsetzungen
    assert G.SplitMix64(0).next_u64() == 0xE220A8397B1DCDAF
    assert int(RB.u64_block([0], 1)[0, 0]) == 0xE220A8397B1DCDAF


def test_stichprobe_zieht_ihre_starts_aus_dem_skalaren_strom():
    """Die Stichprobe von Experiment 5 nimmt als Start die Zufallszahl modulo der Zahl der Zustände: nachgestellt mit der skalaren Vorlage."""
    endpunkt = np.arange(64) % 5                                  # eine erfundene Zuordnung Start -> Endpunkt mit 5 Endpunkten
    st = ev.stichprobe_nk(endpunkt, 30, 3, 9)
    gefunden = []
    for w in range(3):
        rng = G.SplitMix64(B.lauf_seed(9, C.VERFAHREN_STICHPROBE, w))
        gefunden.append(len({int(endpunkt[rng.below(64)]) for _ in range(30)}))
    assert st["gefunden_mittel"] == sum(gefunden) / 3 and st["gefunden_min"] == min(gefunden) and st["gefunden_max"] == max(gefunden)

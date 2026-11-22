"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben.

Die Hervorhebung ist zustandslos (`aktives_preset` vergleicht jeden Regler aus SETTING_SPECS mit dem Preset). Der Test unten stellt
sicher, dass wirklich JEDER Regler der Seitenleiste dort steht: sonst bliebe das Preset trotz Änderung markiert."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import ezg_constants as C
import ezg_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for key, value in query.items():
        at.query_params[key] = value
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    """Button-Typ je Preset-Name (die Preset-Buttons der Seitenleiste)."""
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} steht nicht in der Seitenleiste")


def _anderer_wert(spec, wert):
    """Ein gültiger Wert des Reglers, der vom aktuellen abweicht."""
    if spec is P.SETTING_SPECS["k_slider"]:
        return 7                                         # ein Wert, der bei N = 12 gültig ist (K höchstens N - 1)
    if isinstance(spec.default, bool):
        return not wert
    if spec.options is not None:
        return next(o for o in spec.options if o != wert)
    return spec.hi if wert != spec.hi else spec.lo


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)  # die ersten Buttons der Seitenleiste
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))  # das Stylesheet setzt an der Klasse des Containers an
    assert at.title[0].value


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    typen = _typen(_app())
    assert [name for name, typ in typen.items() if typ == "primary"] == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    at.run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]


def test_jeder_regler_der_seitenleiste_steht_in_setting_specs():
    at = _app()
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(at.sidebar, art) if w.key}
    fehlt = schluessel - set(P.SETTING_SPECS)
    assert not fehlt, f"Regler {sorted(fehlt)} fehlen in SETTING_SPECS: ihre Änderung hebt das aktive Preset nicht auf"
    assert schluessel == set(P.SETTING_SPECS)                                           # und kein Eintrag ohne Regler


@pytest.mark.parametrize("state_key", list(P.SETTING_SPECS))
def test_jede_aenderung_eines_reglers_hebt_die_hervorhebung_auf(state_key):
    at = _app()
    spec = P.SETTING_SPECS[state_key]
    regler = _regler(at, state_key)
    regler.set_value(_anderer_wert(spec, regler.value)).run()
    assert not at.exception
    name = next(iter(C.PRESETS))
    assert _typen(at)[name] != "primary"                       # das Standard-Preset ist nicht mehr markiert
    # markiert ist höchstens ein anderes Preset, und nur, wenn die Änderung genau dessen Werte ergibt (Handbeispiel B, n = 9)
    markiert = [n for n, typ in _typen(at).items() if typ == "primary"]
    assert len(markiert) <= 1 and (not markiert or state_key in {P.PRESET_KEYS[k] for k in C.PRESETS[markiert[0]]})
    # erneutes Anklicken markiert wieder
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert _typen(at)[name] == "primary"


def test_k_wird_auf_n_minus_1_begrenzt():
    at = _app()
    at.sidebar.slider(key="k_slider").set_value(12).run()
    at.sidebar.slider(key="n_slider").set_value(6).run()
    assert not at.exception
    assert at.sidebar.slider(key="k_slider").value == 5
    at = _app(N="5", K="15")                                                            # auch aus der Adresszeile
    assert at.sidebar.slider(key="k_slider").value == 4 and at.sidebar.slider(key="n_slider").value == 5


def test_permalink_wird_begrenzt_und_rastet_ein():
    at = _app(N="99", sn="25", abstiege="450", regel="xyz", rn="2", k="5000", inst="abc", fahrzeug=C.FAHRZEUGE[2], start="11")
    assert at.sidebar.slider(key="n_slider").value == C.N_MAX
    assert at.sidebar.select_slider(key="sn_select").value == 20                         # Gleichstand zwischen 20 und 30: der kleinere Wert
    assert at.sidebar.select_slider(key="sab_select").value == 500
    assert at.sidebar.radio(key="regel_radio").value == C.REGELN[0]                      # unbekannter Text: Standard
    assert at.sidebar.slider(key="rn_slider").value == C.RN_MIN
    assert at.sidebar.select_slider(key="sk_select").value == 1000
    assert at.sidebar.slider(key="inst_slider").value == C.DEFAULT_INST                  # nicht lesbar: Standard
    assert at.sidebar.radio(key="fahrzeug_radio").value == C.FAHRZEUGE[2] and at.sidebar.slider(key="start_slider").value == 11


def test_start_wird_beim_wuerfel_auf_sieben_begrenzt():
    at = _app()
    at.sidebar.radio(key="fahrzeug_radio").set_value(C.FAHRZEUGE[1]).run()
    at.sidebar.slider(key="start_slider").set_value(11).run()
    assert not at.exception and at.sidebar.slider(key="start_slider").value == 11
    at.sidebar.radio(key="fahrzeug_radio").set_value(C.FAHRZEUGE[0]).run()
    assert not at.exception and at.sidebar.slider(key="start_slider").value == C.START_MAX_WUERFEL
    at = _app(start="10")                                                                # auch aus der Adresszeile (Würfel ist Standard)
    assert at.sidebar.slider(key="start_slider").value == C.START_MAX_WUERFEL


def test_zufalls_button_aendert_nur_den_seed_der_landschaft():
    at = _app()
    vorher = {key: _regler(at, key).value for key in P.SETTING_SPECS}
    next(b for b in at.sidebar.button if b.label.startswith("🎲")).click().run()
    assert not at.exception
    nachher = {key: _regler(at, key).value for key in P.SETTING_SPECS}
    assert {k for k in vorher if vorher[k] != nachher[k]} <= {"seed_input"}

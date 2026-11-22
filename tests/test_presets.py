"""Presets und Permalink: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, Begrenzen und Einrasten."""

import ezg_constants as C
import ezg_presets as P
import ezg_scenario as S


def test_every_preset_has_help_and_only_known_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_keys_cover_every_setting():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    assert len({spec.url_param for spec in P.SETTING_SPECS.values()}) == len(P.SETTING_SPECS)


def test_preset_values_are_valid_settings():
    for name, preset in C.PRESETS.items():
        for key, value in preset.items():
            spec = P.SETTING_SPECS[P.PRESET_KEYS[key]]
            assert P.einrasten(spec, value) == value, (name, key)
        assert preset.get("k", C.DEFAULT_K) <= preset.get("n", C.DEFAULT_N) - 1, name          # K höchstens N - 1
        if preset.get("fahrzeug", C.FAHRZEUGE[0]) == C.FAHRZEUGE[0]:
            assert preset.get("start", C.DEFAULT_START) <= C.START_MAX_WUERFEL, name


def test_default_preset_is_empty_and_first_and_presets_differ():
    assert next(iter(C.PRESETS.values())) == {}
    voll = [tuple(preset.get(key, P.SETTING_SPECS[state].default) for key, state in P.PRESET_KEYS.items()) for preset in C.PRESETS.values()]
    assert len(set(voll)) == len(voll)


def test_defaults_liegen_in_den_grenzen():
    for state_key, spec in P.SETTING_SPECS.items():
        assert P.einrasten(spec, spec.default) == spec.default, state_key
    assert C.FAHRZEUGE == S.FAHRZEUGE and C.K_MAX == C.N_MAX - 1 and C.DEFAULT_K <= C.DEFAULT_N - 1
    assert C.START_MAX == 11 and C.START_MAX_WUERFEL == 7        # 12 Touren bei fünf Städten, 8 Zustände des Würfels


def test_einrasten_begrenzt_und_rastet_ein():
    assert P.einrasten(P.SETTING_SPECS["n_slider"], 99) == C.N_MAX and P.einrasten(P.SETTING_SPECS["n_slider"], -3) == C.N_MIN
    assert P.einrasten(P.SETTING_SPECS["sn_select"], 14) == 12 and P.einrasten(P.SETTING_SPECS["sn_select"], 999) == 50
    assert P.einrasten(P.SETTING_SPECS["sn_select"], 25) == 20        # Gleichstand: der kleinere Wert
    assert P.einrasten(P.SETTING_SPECS["sk_select"], 5000) == 1000
    assert P.einrasten(P.SETTING_SPECS["regel_radio"], "xyz") == C.REGELN[0] and P.einrasten(P.SETTING_SPECS["regel_radio"], C.REGELN[1]) == C.REGELN[1]

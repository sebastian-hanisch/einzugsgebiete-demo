"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets."""

# Experiment 1: Handbeispiele
FAHRZEUGE = ("Würfel von Hand", "Rundtour n = 5, Matrix A", "Rundtour n = 5, Matrix B")
REGELN = ("steilster Abstieg", "zufällig verbessernd")
START_MAX, START_MAX_WUERFEL, DEFAULT_START = 11, 7, 0     # 12 Touren bei fünf Städten, 8 Zustände des Würfels

# Experimente 2 und 6: aufgezählte Rundtour
RN_MIN, RN_MAX, DEFAULT_RN = 5, 9, 7
RINST_MIN, RINST_MAX, DEFAULT_RINST = 5, 30, 10
RSEED_MAX, DEFAULT_RSEED = 999, 0

# Experiment 3: Stichprobe auf großen Rundtouren
SN_OPTIONEN = (12, 20, 30, 50)
DEFAULT_SN = 20
SAB_OPTIONEN = (100, 200, 500)
DEFAULT_SAB = 200
STICHPROBE_FAMILIE = "gleich"
SAETTIGUNG = 0.9                                            # ab diesem Anteil verschiedener Endpunkte gilt die Stichprobe als gesättigt

# Experimente 4 und 5: NK-Modell
N_MIN, N_MAX, DEFAULT_N = 4, 16, 12
K_MIN, K_MAX, DEFAULT_K = 0, N_MAX - 1, 2
SEED_MAX, DEFAULT_SEED = 999999, 1
INST_MIN, INST_MAX, DEFAULT_INST = 5, 30, 10
K_STICHPROBE = (10, 100, 1000, 10000)                       # Zahl der Abstiege je Stichprobe
DEFAULT_SK = 100
WIEDERHOLUNGEN = 100
CHAO_NAH = 0.9                                              # unter diesem Verhältnis zur wahren Zahl warnt das Verdikt

# Verfahrensnummern für ezg_basis.lauf_seed (getrennte Zufallsströme je Zweck)
VERFAHREN_STICHPROBE = 0
VERFAHREN_ROUTE = 1

NULL = 1e-9                                                 # Unterschiede darunter gelten als Rundung

COLOR_LINE = "#2F6B65"
COLOR_SECOND = "#4c78a8"
COLOR_THIRD = "#d98a2b"
COLOR_GREY = "rgba(120,120,120,0.75)"
GEBIET_FARBEN = ("#2F6B65", "#d98a2b", "#4c78a8", "#8e5ea2", "#c44e52", "#7f7f7f")
FAMILIEN_FARBEN = {"gleich": "#2F6B65", "cluster": "#4c78a8", "gitter": "#d98a2b", "netz": "#8e5ea2"}

PRESETS = {
    "Würfel von Hand (Voreinstellung)": {},
    "Rundtour n = 5": {"fahrzeug": FAHRZEUGE[1]},
    "Rundtour n = 5, ein Optimum": {"fahrzeug": FAHRZEUGE[2]},
    "Rundtour n = 8": {"rn": 8},
    "Rundtour n = 9": {"rn": 9},
    "NK, K = 4": {"n": 16, "k": 4},
    "NK, K = 8": {"n": 16, "k": 8},
    "Stichprobe n = 30": {"sn": 30},
}
PRESET_HELP = {
    "Würfel von Hand (Voreinstellung)": "Das Handbeispiel: acht Zustände, zwei lokale Optima mit Einzugsgebieten von 5 und 3 Starts.",
    "Rundtour n = 5": "Fünf Städte, zwölf Touren, Abstände von Hand gesetzt (Matrix A): zwei lokale Optima mit Gebieten von 10 und 2 Touren.",
    "Rundtour n = 5, ein Optimum": "Fünf Städte mit anderen Abständen (Matrix B): nur ein lokales Optimum, jeder Abstieg findet die kürzeste Tour.",
    "Rundtour n = 8": "Experiment 2 mit 8 Städten: 2520 Touren je Instanz, jede ist ein Start.",
    "Rundtour n = 9": "Experiment 2 mit 9 Städten: 20160 Touren je Instanz, jede ist ein Start.",
    "NK, K = 4": "Experimente 4 und 5 auf einer NK-Landschaft mit 16 Genen und K = 4: 65536 Starts.",
    "NK, K = 8": "Experimente 4 und 5 mit K = 8: viel mehr und viel kleinere Einzugsgebiete.",
    "Stichprobe n = 30": "Experiment 3 mit 30 Städten: zu groß zum Aufzählen, 200 Abstiege von Zufallstouren.",
}

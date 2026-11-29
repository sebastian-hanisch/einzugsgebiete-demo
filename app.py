"""Einzugsgebiete: wohin führt ein Abstieg? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Zweites Stück der Reihe „Landschaften, Einstellung und Vergleich“: Einzugsgebiete des steilsten Abstiegs vollständig gezählt (Rundtour mit
2-opt, NK-Modell), Stichprobe gegen Aufzählung, Einfluss der Abstiegsregel. Aufbau nach DEMO-PLAYBOOK.md §2.

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import ezg_basins as G
import ezg_constants as C
import ezg_evaluation as ev
import ezg_layout as LY
import ezg_presets as P
import ezg_scenario as S
import ezg_texts as T
import ezg_visualization as V

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Einzugsgebiete: wohin führt ein Abstieg? – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _hand(fahrzeug):
    h = S.handlandschaft(fahrzeug)
    return h, ev.analyse(h["kosten"], h["tabelle"], mit_regel=True)


@st.cache_data(show_spinner=False)
def _route(n, je_familie, start):
    return ev.route_viele(n, je_familie, start, mit_regel=True)


@st.cache_data(show_spinner=False)
def _stichprobe_route(n, idx, abstiege):
    return ev.stichprobe_route(n, C.STICHPROBE_FAMILIE, idx, abstiege)


@st.cache_data(show_spinner=False)
def _nk(n, k, idx):
    return ev.nk_eine(n, k, idx)


@st.cache_data(show_spinner=False)
def _nk_viele(n, k, start, instanzen):
    return ev.nk_viele(n, k, start, instanzen)


@st.cache_data(show_spinner=False)
def _stichprobe_nk(n, k, idx, abstiege):
    return ev.stichprobe_nk(_nk(n, k, idx)["endpunkt"], abstiege, C.WIEDERHOLUNGEN, idx)


@st.cache_data(show_spinner=False)
def _messung():
    return ev.lade_messung()


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in ezg_layout.py).
st.html(LY.kopf_css(LY.dunkles_design()))
with st.container(key="kopf"):
    st.title("🏞️ Einzugsgebiete: wohin führt ein Abstieg?")
st.markdown(T.EINLEITUNG)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/abstieg-einzugsgebiete-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Von einer Startlösung aus geht ein **Abstieg** Schritt für Schritt zum besten Nachbarn, solange dieser besser ist. Er endet in einem **lokalen Optimum**: einer Lösung, die kein Nachbar mehr übertrifft. Alle Starts, die im selben Optimum enden, bilden dessen **Einzugsgebiet**, so wie das Land, dessen Regen in dieselbe Senke fließt. Der **Erfolg** ist der Anteil der Starts, die in einem besten Optimum enden.

Die Demo zählt das für Rundtouren und das NK-Modell vollständig aus und zeigt bei den Rundtouren, dass der Erfolg zwischen Aufgaben gleicher Größe weit auseinanderliegen kann, obwohl ihre Rauigkeitszahl dieselbe ist. Alle Aufgaben sind erfunden. Vollständig gezählt wird nur für kleine Aufgaben; bei den Rundtouren gibt es dort wenige Optima, beim NK-Modell je nach Einstellung von wenigen bis zu sehr vielen.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/abstieg-einzugsgebiete-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktionieren Abstieg und Einzugsgebiet", expanded=True):
    st.markdown(T.SO_FUNKTIONIERT)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

P.load_permalink_settings()
P.init_session_state_defaults()
P.klemme()

with st.sidebar:
    P.sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("👣 Ein Abstieg (Experiment 1)")
    fahrzeug = st.radio("Handbeispiel", C.FAHRZEUGE, key="fahrzeug_radio", on_change=P.klemme, help="Drei von Hand gesetzte Landschaften: ein Würfel mit acht Zuständen und zwei Rundtouren mit fünf Städten.")
    start = st.slider("Startzustand", *P.bounds("start_slider"), key="start_slider", on_change=P.klemme,
                      help="Nummer des Starts. Der Würfel hat die Zustände 0 bis 7 (ein größerer Wert wird auf 7 gesetzt), die Rundtour die Touren 0 bis 11.")
    regel = st.radio("Abstiegsregel", C.REGELN, key="regel_radio", help="Die Erklärung beider Regeln steht in Experiment 1.")
    st.header("🚚 Rundtour aufgezählt (Experimente 2 und 6)")
    rn = st.slider("Städte n", *P.bounds("rn_slider"), key="rn_slider", help="Alle (n−1)!/2 Touren sind Starts.")
    rinst = st.slider("Instanzen je Familie", *P.bounds("rinst_slider"), key="rinst_slider", help="Vier Familien; die Zahl gilt je Familie.")
    rseed = st.number_input("Zufalls-Seed der Rundtour-Instanzen", *P.bounds("rseed_input"), key="rseed_input", step=1, help="Laufende Nummer der ersten Instanz je Familie.")
    st.header("🎲 Rundtour als Stichprobe (Experiment 3)")
    sn = st.select_slider("Städte n", options=C.SN_OPTIONEN, key="sn_select", help="Zu groß zum Aufzählen: Abstiege von Zufallstouren auf einer gleichverteilten Instanz.")
    sab = st.select_slider("Abstiege", options=C.SAB_OPTIONEN, key="sab_select", help="Zahl der Abstiege der Stichprobe.")
    st.header("🧬 NK-Modell (Experimente 4 und 5)")
    n = st.slider("Gene N", *P.bounds("n_slider"), key="n_slider", on_change=P.klemme, help="Die Landschaft hat 2^N Zustände; jeder ist ein Start.")
    k = st.slider("Wechselwirkung K", *P.bounds("k_slider"), key="k_slider", on_change=P.klemme,
                  help="An wie vielen weiteren (zyklisch folgenden) Genen ein Beitrag hängt. K ist höchstens N − 1; ein größerer Wert wird auf N − 1 gesetzt.")
    seed = st.number_input("Zufalls-Seed der Landschaft", *P.bounds("seed_input"), key="seed_input", step=1, help="Laufende Nummer der Landschaft; Experiment 4 nimmt auch die folgenden Nummern.")
    inst = st.slider("Landschaften", *P.bounds("inst_slider"), key="inst_slider", help="Experiment 4: Zahl der Landschaften mit gleichem N und K.")
    sk = st.select_slider("Abstiege je Stichprobe k", options=C.K_STICHPROBE, key="sk_select", help="Experiment 5: so viele Zufallsstarts je Stichprobe, 100 Stichproben.")
    st.button("🎲 Neue Landschaft generieren", width="stretch", on_click=P.randomize_seed)

start, rn, rinst, rseed, sn, sab = int(start), int(rn), int(rinst), int(rseed), int(sn), int(sab)
n, k, seed, inst, sk = int(n), int(k), int(seed), int(inst), int(sk)
P.sync_query_params({
    "fahrzeug_radio": fahrzeug, "start_slider": start, "regel_radio": regel, "rn_slider": rn, "rinst_slider": rinst, "rseed_input": rseed, "sn_select": sn,
    "sab_select": sab, "n_slider": n, "k_slider": k, "seed_input": seed, "inst_slider": inst, "sk_select": sk,
})

# --- Experiment 1 (Primäransicht) ------------------------------------------------------------------------------------------------------------

hand, ha = _hand(fahrzeug)
start = min(start, ha["zustaende"] - 1)
weg = ev.pfad(ha["zeiger"], start)
st.markdown("## 🎯 Experiment 1: Ein Abstieg, ein Einzugsgebiet")
st.caption(f"{fahrzeug}: {ha['zustaende']} Zustände, {ha['nachbarn']} Nachbarn je Zustand, Wert = {hand['wertname']} "
           f"({'größer' if hand['groesser_besser'] else 'kleiner'} ist besser). Start: Zustand {hand['namen'][start]}.")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Lokale Optima", f"{ha['zahl_optima']}")
m2.metric("Erfolg, steilster Abstieg", ev.de(ha["erfolg"], 3), delta=f"{sum(int(g) for g, o in zip(ha['groessen'], ha['optima']) if ha['global'][o])} von {ha['zustaende']} Starts", delta_color="off")
# Delta immer als „mein Wert minus Referenz“ (zufällig verbessernd minus steilster Abstieg).
m3.metric("Erfolg, zufällig verbessernd", ev.de(ha["erfolg_zufall"], 3), delta=f"{ev.de(ha['erfolg_zufall'] - ha['erfolg'], 3)} gegen steilsten", delta_color="off")
m4.metric("Auswertungen dieses Abstiegs", f"{1 + len(weg) * ha['nachbarn']}", delta=f"1 für den Start, dann {len(weg)} mal {ha['nachbarn']} Nachbarn", delta_color="off")
if hand["wuerfel"]:
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(V.build_wuerfel(hand["werte"], ha, weg), width="stretch", key="wuerfel_chart")
        st.caption("Ecken: Zustand|Fitness. Pfeile: steilster Anstieg. Farbe: Einzugsgebiet. Dunkler Rand: der gewählte Abstieg.")
    with c2:
        st.plotly_chart(V.build_zustaende(hand["namen"], hand["werte"], ha, weg, hand["wertname"]), width="stretch", key="zustand_chart")
        st.caption("Balken: Fitness je Zustand. Farbe: Einzugsgebiet. Dunkler Rand: der gewählte Abstieg. ★: lokales Optimum.")
else:
    st.plotly_chart(V.build_zustaende(hand["namen"], hand["werte"], ha, weg, hand["wertname"]), width="stretch", key="zustand_chart")
    st.caption("Zustände sind die zwölf Touren in der Schreibweise 0-a-b-c-d (Reihenfolge der Städte). Farbe: Einzugsgebiet. Dunkler Rand: der gewählte Abstieg. ★: lokales Optimum.")
st.markdown(
    "| Zustand | " + hand["wertname"] + " | bester Nachbar | Endpunkt (steilster) | Schritte | Wahrscheinlichkeit, das Beste zu erreichen (zufällig verbessernd) |\n|---|---|---|---|---|---|\n" + "\n".join(
        f"| {hand['namen'][i]}{' ←' if i == start else ''} | {ev.de(float(hand['werte'][i]), 0)} | {'– (lokales Optimum)' if ha['zeiger'][i] == i else hand['namen'][int(ha['zeiger'][i])]} | "
        f"{hand['namen'][int(ha['endpunkt'][i])]} | {int(ha['schritte'][i])} | {ev.de(float(ha['p_zufall'][i]), 3)} |" for i in range(ha["zustaende"]))
)
kind, text = ev.verdict_abstieg(ha, hand["namen"], start, regel, hand["groesser_besser"], hand["werte"])
getattr(st, kind)(text)
with st.expander("Erklärung: die zwei Abstiegsregeln"):
    st.markdown(T.ERKLAERUNG_REGELN)

# --- Kernfragen ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfragen")
st.markdown("**1. Wohin führt ein Abstieg, und wie groß ist sein Gebiet?** Die Antwort für das Handbeispiel steht im Verdikt direkt über diesem Abschnitt.")
st.markdown("**2. Wie oft findet ein Abstieg das Beste?**")
k_hand = 3
st.info(f"{fahrzeug}: Erfolg p = {ev.de(ha['erfolg'], 3)} (steilster Abstieg). Mindestens ein Treffer in 1, 2 und {k_hand} unabhängigen Zufallsstarts: "
        + ", ".join(ev.de(G.mindestens_ein_treffer(ha["erfolg"], kk), 3) for kk in (1, 2, k_hand))
        + f"; erwartet werden 1/p = {ev.de(1 / ha['erfolg'], 2)} Starts bis zum ersten Treffer. Wie p mit der Größe der Aufgabe fällt, zeigen die Experimente 2 bis 4.")
st.markdown("**3. Was zeigt eine Stichprobe von Abstiegen?**")
if ha["zahl_optima"] == 1:
    st.info(f"{fahrzeug}: Es gibt nur ein Optimum, jede Stichprobe findet es. Bei vielen kleinen Gebieten bleibt eine Stichprobe weit unter der wahren Zahl; das misst Experiment 5.")
else:
    st.info(f"{fahrzeug}: {k_hand} Zufallsstarts finden erwartet {ev.de(G.erwartete_verschiedene(ha['groessen'], k_hand), 2)} der {ha['zahl_optima']} Optima. "
            "Bei vielen kleinen Gebieten bleibt die Stichprobe weit unter der wahren Zahl; das misst Experiment 5.")

st.markdown("---")

# --- Experiment 2 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Wie viele Optima, wie groß die Gebiete, wie schwankt der Erfolg?")
st.caption(f"Rundtour mit n = {rn} Städten, {rinst} Instanzen je Familie (laufende Nummern {rseed} bis {rseed + rinst - 1}), 2-opt; jede Tour ist ein Start.")
with st.spinner("Zähle alle Touren aller Instanzen auf (bei n = 9 einige Sekunden) …"):
    ro = _route(rn, rinst, rseed)
r1, r2, r3, r4 = st.columns(4)
r1.metric("Starts je Instanz", f"{ro['touren']}", delta=f"{ro['nachbarn']} Nachbarn je Tour", delta_color="off")
r2.metric("Lokale Optima, Mittel", ev.de(ro["optima_mittel"], 2), delta=f"höchstens {ro['optima_max']}", delta_color="off")
r3.metric("Erfolg, Mittel", ev.de(ro["erfolg_mittel"], 3), delta=f"{ev.de(ro['erfolg_min'], 3)} bis {ev.de(ro['erfolg_max'], 3)}", delta_color="off")
r4.metric("Exakte Autokorrelation ρ(1)", ev.de(ro["rho1"], 4), delta="in allen Instanzen gleich", delta_color="off")
c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(V.build_route_erfolg(ro["zeilen"]), width="stretch", key="route_erfolg_chart")
with c2:
    st.plotly_chart(V.build_optima_haeufigkeit(ro["zeilen"]), width="stretch", key="optima_chart")
kind, text = ev.verdict_route(ro)
getattr(st, kind)(text)
with st.expander("Eingefrorene Messung: n = 7 bis 10, vier Familien, zwei Messreihen"):
    st.markdown(ev.tabelle_route(_messung()))
    st.caption("Je Messreihe 120 Instanzen bei n = 7, 8, 9 (vier Familien zu je 30) und 40 bei n = 10. Wo sich die Messreihen unterscheiden, steht das Band. "
               "Quelle: ezg_messung.json, erzeugt von tools/ezg_make_messung.py.")

st.markdown("---")

# --- Experiment 3 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Wächst das Problem mit n?")
st.caption(f"Eine gleichverteilte Instanz mit n = {sn} Städten (laufende Nummer {rseed}), {sab} steilste 2-opt-Abstiege von Zufallstouren. Nicht aufgezählt.")
with st.spinner(f"Rechne {sab} Abstiege (bei n = 50 und 500 Abstiegen einige Sekunden) …"):
    sr = _stichprobe_route(sn, rseed, sab)
s1, s2, s3, s4 = st.columns(4)
s1.metric("Abstiege zur besten bekannten Tour", f"{sr['treffer']} von {sr['abstiege']}", delta=ev.pz(sr["erfolg"]), delta_color="off")
s2.metric("Verschiedene Endpunkte", f"{sr['verschiedene']}", delta="Untergrenze der Zahl der Optima", delta_color="off")
s3.metric("Auswertungen je Abstieg (voll)", ev.de(sr["kosten_abstieg"], 0), delta=f"{sr['nachbarn']} Nachbarn je Schritt", delta_color="off")
s4.metric("Auswertungen bis zum Treffer (rechnerisch)", ev.de(sr["kosten_abstieg"] / sr["erfolg"], 0), delta="Quotient zweier Mittelwerte", delta_color="off")
st.plotly_chart(V.build_verlauf(sr["verlauf"]), width="stretch", key="verlauf_chart")
kind, text = ev.verdict_route_stichprobe(sr)
getattr(st, kind)(text)
st.plotly_chart(V.build_erfolg_gegen_n(_messung()), width="stretch", key="erfolg_n_chart")
st.caption("Eingefrorene Messung, Messreihe A: Erfolg gegen n. Durchgezogen: aufgezählt (n = 7 bis 10). Gepunktet: Stichproben je Familie; bei n = 12 und 13 gegen die bewiesen "
           "kürzeste Tour, bei n = 30 und 50 gegen die beste bekannte Tour (nicht bewiesen optimal).")
with st.expander("Eingefrorene Messung: Stichproben bei n = 12, 13, 30 und 50"):
    st.markdown(ev.tabelle_route_stichprobe(_messung()))
    st.caption("Zwei Messreihen als Band. Quelle: ezg_messung.json, erzeugt von tools/ezg_make_messung.py.")

st.markdown("---")

# --- Experiment 4 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: NK-Modell, Verteilung der Einzugsgebiete")
st.caption(f"NK-Landschaft mit N = {n}, K = {k}, Zufalls-Seed {seed}: alle {2 ** n} Zustände sind Starts, steilster Anstieg (ein Bit je Schritt). "
           f"Dazu {inst} Landschaften gleichen K (Zufalls-Seeds {seed} bis {seed + inst - 1}).")
with st.spinner(f"Zähle {inst} Landschaften auf (wenige Sekunden) …"):
    na = _nk(n, k, seed)
    nv = _nk_viele(n, k, seed, inst)
n1, n2, n3, n4 = st.columns(4)
n1.metric("Einzugsgebiete", f"{na['zahl_optima']}", delta=f"effektive Zahl {ev.de(na['effektiv'], 1)}", delta_color="off")
n2.metric("Erfolg", ev.pz(na["erfolg"], 2), delta=f"1/p = {ev.de(1 / na['erfolg'], 1)} Starts", delta_color="off")
n3.metric("Größtes Gebiet", ev.pz(na["groesstes"]), delta=f"zehn größte: {ev.pz(na['top10'])}", delta_color="off")
n4.metric("Auswertungen je Anstieg (voll)", ev.de(na["kosten_abstieg"], 0), delta=f"{n} Nachbarn je Schritt", delta_color="off")
c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(V.build_rang(na["groessen"], na["zustaende"]), width="stretch", key="rang_chart")
with c2:
    st.plotly_chart(V.build_hoehe(na["hoehen"], na["groessen"], na["zustaende"]), width="stretch", key="hoehe_chart")
st.plotly_chart(V.build_optima_instanzen(nv["zeilen"], nv["erwartung_voll"] if k == n - 1 else None), width="stretch", key="optima_instanzen_chart")
kind, text = ev.verdict_nk(na, n, k, nv)
getattr(st, kind)(text)
with st.expander("Eingefrorene Messung: N = 16, fünf Werte von K, zweimal 30 Landschaften"):
    st.markdown(ev.tabelle_nk(_messung()))
    st.markdown("Erwarteter Anteil der gefundenen verschiedenen Optima nach k Abstiegen von Zufallsstarts (exakt aus den Gebietsgrößen, Mittel über 30 Landschaften):")
    st.markdown(ev.tabelle_nk_gefunden(_messung()))
    st.caption("Zwei Messreihen als Band. Quelle: ezg_messung.json, erzeugt von tools/ezg_make_messung.py.")

st.markdown("---")

# --- Experiment 5 ----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 5: Stichprobe gegen Aufzählung")
st.caption(f"Dieselbe NK-Landschaft (N = {n}, K = {k}, Zufalls-Seed {seed}): {C.WIEDERHOLUNGEN} Stichproben von je {sk} Zufallsstarts gegen die aufgezählte Wahrheit.")
sn_k = _stichprobe_nk(n, k, seed, sk)
st.plotly_chart(V.build_gefunden(na["groessen"], sn_k), width="stretch", key="gefunden_chart")
st.caption("Punkte: Mittel der 100 Stichproben, Balken: kleinster und größter Wert. Chao 1 schätzt die Zahl der Optima aus den Einzel- und Doppelfunden (Formel im 📐-Expander).")
kind, text = ev.verdict_chao(na, sn_k)
getattr(st, kind)(text)
with st.expander("Eingefrorene Messung: Chao 1 gegen die wahre Zahl (N = 16, K = 4 und 8)"):
    st.markdown(ev.tabelle_chao(_messung()))
    st.caption("Je Zelle zweimal 20 Landschaften × 100 Stichproben. Quelle: ezg_messung.json, erzeugt von tools/ezg_make_messung.py.")

st.markdown("---")

# --- Experiment 6 (im Expander) --------------------------------------------------------------------------------------------------------------

with st.expander("🔬 Experiment 6: Die Regel ändert die Gebiete"):
    st.caption(f"Dieselben Rundtour-Instanzen wie in Experiment 2 (n = {rn}): Erfolg des steilsten Abstiegs gegen die Regel „zufällig verbessernd“, beide exakt.")
    st.plotly_chart(V.build_regel(ro["zeilen"]), width="stretch", key="regel_chart")
    kind, text = ev.verdict_regel(ro)
    getattr(st, kind)(text)
    st.markdown("**Eingefrorene Messung, Rundtour** (n = 7 bis 10):")
    st.markdown(ev.tabelle_route_regel(_messung()))
    st.markdown("**Eingefrorene Messung, NK-Modell** (N = 16, zweimal 30 Landschaften je K):")
    st.markdown(ev.tabelle_nk_regel(_messung()))
    st.caption("Quelle: ezg_messung.json, erzeugt von tools/ezg_make_messung.py.")

st.markdown("---")

# --- Grenzen ---------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(T.GRENZEN)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/abstieg-einzugsgebiete-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind Zustände mit je einer Menge von Nachbarn und einem Wert (kleiner ist besser). Gesucht ist, wohin der steilste Abstieg von jedem Start führt und welcher Anteil der Starts ein bestes Optimum erreicht. Die folgenden Symbole ergänzen die Tabelle in der Formulierung unten.

| Symbol | Bedeutung |
|---|---|
| $m_{\text{eff}}$ | effektive Zahl der Optima |
| $P_k$ | Wahrscheinlichkeit, dass mindestens einer von $k$ Zufallsstarts ein bestes Optimum erreicht |
| $V(x)$ | Menge der strikt besseren Nachbarn von $x$ |
| $P(x)$ | Wahrscheinlichkeit, von $x$ aus mit der Regel „zufällig verbessernd“ ein globales Optimum zu erreichen |
| $S$, $f_1$, $f_2$ | Zahl der verschiedenen Endpunkte einer Stichprobe, davon genau einmal bzw. genau zweimal gefundene |
| $\hat S$ | Schätzung Chao 1 für die Zahl der Optima |
| $s$ | Zahl der Schritte eines Abstiegs |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/abstieg-einzugsgebiete-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(T.FORMELN)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Landschaften: Rauigkeit bis Verfahrenswahl](https://sebastianhanisch.net/konzepte-landschaften-einstellung-vergleich.html)."
)

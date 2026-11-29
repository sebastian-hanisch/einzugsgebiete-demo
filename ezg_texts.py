"""Feste Texte der App. Der Abschnitt GRENZEN steht wortgleich in der README (tests/test_claims.py vergleicht)."""

EINLEITUNG = """
Ein **Abstieg** geht von einer Lösung immer zum besten Nachbarn, bis kein Nachbar mehr besser ist: er endet in einem **lokalen Optimum**.
Alle Starts, die im selben Optimum enden, bilden dessen **Einzugsgebiet**. Wie groß das Einzugsgebiet des besten Optimums ist, entscheidet,
wie oft ein Abstieg das Beste findet: das ist der **Erfolg** eines Abstiegs. Diese Demo zählt Einzugsgebiete vollständig aus, an der
**Rundtour** (2-opt, bis 9 Städte live) und am **NK-Modell** (bis 65536 Zustände), und zeigt, was eine **Stichprobe** von Abstiegen davon sieht.

Zweites Stück der Reihe „Landschaften, Einstellung und Vergleich“. Der Vorgänger misst die Rauigkeit als eine Zahl, die auf der Rundtour für
alle Instanzen gleicher Größe gleich ist; hier steht, was diese Zahl nicht sieht. Alle Instanzen sind erfunden (von Hand gesetzt oder
Zufallszahlen), es gibt keine reale Datenquelle. Direkt unter dieser Einleitung: der Expander **💬 In einfachen Worten** für den Einstieg ohne
Vorkenntnisse. Weiter unten: fünf Abschnitte **🔬 Experiment**, ein sechstes Experiment im Expander
**Die Regel ändert die Gebiete**, der Abschnitt **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""

SO_FUNKTIONIERT = """
1. **Landschaft.** Zustände (Touren oder Bitfolgen), eine Nachbarschaft und ein Wert je Zustand. Bei der Rundtour ist kleiner besser
   (Tourlänge), beim Würfel und beim NK-Modell größer (Fitness); das Wort „Abstieg“ steht hier für beide Richtungen.
2. **Steilster Abstieg.** Alle Nachbarn bewerten, zum besten gehen, solange er strikt besser ist. Das kostet je Schritt so viele
   **Auswertungen**, wie es Nachbarn gibt (Zählweise „voll“), auch im letzten Schritt, der keinen besseren findet; die Bewertung des
   Starts zählt als eine weitere Auswertung.
3. **Einzugsgebiet.** Jeder Zustand ist ein möglicher Start. Die Demo lässt von **jedem** Start absteigen und zählt, wo er endet.
4. **Erfolg.** Der Anteil der Starts, deren Abstieg im besten Optimum endet. Bei Erfolg p findet mindestens einer von k unabhängigen
   Zufallsstarts das Beste mit Wahrscheinlichkeit 1 − (1 − p)ᵏ.
5. **Warum das zählt:** Eine Stichprobe von Abstiegen findet zuerst die großen Gebiete. Wie viele Optima es gibt und ob das beste dabei
   war, weiß man danach nicht; die Experimente 3 und 5 messen, wie groß diese Lücke ist.
"""

ERKLAERUNG_REGELN = """
| Regel | Was sie tut | Folge für das Einzugsgebiet |
|---|---|---|
| **steilster Abstieg** | Geht zum besten Nachbarn, solange er strikt besser ist; bei Gleichstand der erste in fester Reihenfolge. | Jeder Start gehört zu genau einem Optimum. |
| **zufällig verbessernd** | Wählt gleichverteilt einen der strikt besseren Nachbarn. | Jeder Start hat je Optimum eine Wahrscheinlichkeit; die Demo rechnet sie exakt, ohne zu würfeln. |

Eine „erste Verbesserung“ in **fester** Zugreihenfolge ist eine dritte Regel, deren Ergebnis an der Reihenfolge hängt. Sie ist hier nicht gemessen.
"""

GRENZEN = """
| Annahme oder Grenze | Was dahinter steht | Wer setzt an |
|---|---|---|
| **Beim steilsten Abstieg gehört jeder Start zu genau einem lokalen Optimum, und dieses Optimum ist ein einzelner Zustand.** | Hier gilt das, weil keine zwei Nachbarn denselben Wert haben: die Handbeispiele sind so gesetzt, die Beiträge des NK-Modells sind stetig gleichverteilt, und bei den Rundtouren mit Zufallskoordinaten kam ein Gleichstand in der Messung nicht vor. | Nachfolger „Plateaus“ hebt die Annahme auf: bei groben oder ganzzahligen Werten hängt der Endpunkt an der Gleichstandsregel. |
| **Die lokalen Optima sind einzelne Ziele; es genügt zu wissen, wie viele es sind und wie groß ihre Einzugsgebiete sind.** | Diese Demo fragt, wohin ein Abstieg führt, und sagt nicht, wie die Endpunkte zueinander liegen. | Nachfolger „Tal oder Trichter“ hebt die Annahme auf. |
| **Ein gemessenes Merkmal der Landschaft ist für die Wahl eines Verfahrens nützlich.** | Diese Demo misst Merkmale (Erfolg, Zahl der Optima, Größe der Gebiete) und prüft **nicht**, ob eines davon bei der Wahl eines Verfahrens hilft. Das ist **nicht gesichert**. | Nachfolger „Wann lohnt Auswählen?“ prüft es. |
| Abstiegsregel | Alle Zahlen gelten für den steilsten Abstieg, wo nichts anderes steht. Der Erfolg ist eine Eigenschaft von Landschaft und Regel (Experiment 6). Erste Verbesserung in fester Reihenfolge und Seitwärtsschritte sind nicht gemessen. | Gegenstück „Nachbarschaft“ (Zugreihenfolge), Nachfolger „Plateaus“ (Seitwärtsschritte). |
| Zählweise | Budget-Einheit ist die Auswertung, gezählt wird „voll“: die Bewertung der Startlösung zählt 1, danach kostet jeder Schritt M Auswertungen bei M Nachbarn, auch der letzte ohne Verbesserung: zusammen 1 + (Schritte + 1) · M. Die Einzugsgebiete gelten für die volle 2-opt-Nachbarschaft; mit Nachbarlisten oder einer Warteschlange können es andere Gebiete sein (nicht gemessen). | Den Umschalter der Zählweisen zeigt das Gegenstück „Nachbarschaft“. |
| Aufgezählt ist nur bis 10 Städte bzw. 16 Gene. | Dort hat die Rundtour wenige Optima: die Aufzählung zeigt den leichten Fall. Für 12 und 13 Städte ist die Referenz bewiesen (Bellman-Held-Karp), darüber gilt „beste bekannte Tour“, **nicht bewiesen optimal**; der wahre Erfolg kann dort kleiner sein als der gemessene Anteil. 14 bis 29 Städte sind in der eingefrorenen Messung nicht enthalten. | – |
| Zahlen aus Stichproben | Die Zahl verschiedener Endpunkte ist eine **Untergrenze** für die Zahl der Optima. Chao 1 liegt im Mittel darunter (K = 4 und 8 hier); einzelne Stichproben können die wahre Zahl überschreiten. | – |
| „Auswertungen bis zum ersten Treffer“ | Kosten je Abstieg geteilt durch den Erfolg: ein Quotient zweier Mittelwerte, kein gemessener Lauf. | – |
"""

FORMELN = r"""
**Lesehilfe.** Gegeben sind Zustände $x \in X$, je Zustand eine Menge von $M$ Nachbarn und ein Wert $c(x)$ (kleiner ist besser; beim
NK-Modell $c = -f$). Gesucht ist, wohin der Abstieg von jedem Start führt.

| Symbol | Bedeutung |
|---|---|
| $X$ | Menge aller Zustände: $(n-1)!/2$ Touren oder $2^N$ Bitfolgen |
| $M$ | Zahl der Nachbarn je Zustand: $n(n-3)/2$ bei 2-opt, $N$ beim NK-Modell |
| $b(x)$ | bester Nachbar von $x$, falls strikt besser, sonst $x$ selbst |
| $e(x)$ | Endpunkt des steilsten Abstiegs von $x$: $b$ wiederholt angewandt, bis sich nichts ändert |
| $B_\beta$ | Einzugsgebiet des lokalen Optimums $\beta$: alle $x$ mit $e(x) = \beta$ |
| $p_\beta$ | Anteil der Starts im Gebiet: $\lvert B_\beta \rvert / \lvert X \rvert$ |
| $p$ | Erfolg: Summe der $p_\beta$ über die globalen Optima |
| $k$ | Zahl unabhängiger, gleichverteilter Zufallsstarts |

**Effektive Zahl der Optima** (1 bei einem einzigen Gebiet, gleich der Zahl der Optima bei gleich großen Gebieten):

$$m_{\text{eff}} = \frac{1}{\sum_\beta p_\beta^2}$$

**Mehrfachstart.** Mindestens ein Treffer in $k$ Starts und erwartete Zahl der Starts bis zum ersten Treffer:

$$P_k = 1 - (1 - p)^k, \qquad \frac{1}{p}$$

**Erwartete Zahl verschiedener gefundener Optima** und erwarteter Anteil der Starts in den gefundenen Gebieten:

$$\sum_\beta \left(1 - (1 - p_\beta)^k\right), \qquad \sum_\beta p_\beta \left(1 - (1 - p_\beta)^k\right)$$

**Chao 1** aus einer Stichprobe mit $S$ verschiedenen Endpunkten, davon $f_1$ genau einmal und $f_2$ genau zweimal gefunden (ohne Doppelfund
$S + f_1 (f_1 - 1)/2$):

$$\hat S = S + \frac{f_1^2}{2 f_2}$$

**Zufällig verbessernd.** Wahrscheinlichkeit $P(x)$, von $x$ aus ein globales Optimum zu erreichen, mit $V(x)$ = Menge der strikt besseren
Nachbarn: $P = 1$ in einem globalen Optimum, $P = 0$ in jedem anderen lokalen Optimum, sonst

$$P(x) = \frac{1}{\lvert V(x) \rvert} \sum_{y \in V(x)} P(y)$$

Der Erfolg dieser Regel ist das Mittel von $P$ über alle Starts.

**Kosten** eines steilsten Abstiegs mit $s$ Schritten, voll gezählt (1 für die Bewertung der Startlösung), und rechnerische Kosten bis zum ersten Treffer (Quotient zweier Mittelwerte):

$$1 + (s + 1) \cdot M, \qquad \frac{\overline{1 + (s+1) \cdot M}}{p}$$

Das ist die vollständige Rechnung der Demo; es gibt kein Optimierungsmodell mit Nebenbedingungen, nur diese Definitionen.

**Literatur.** Gelesen: Tomassini, Vérel, Ochoa, arXiv 1207.4442 (NK-Landschaften mit N = 14, 16, 18 vollständig aufgezählt, steilster Anstieg:
die Größe des Einzugsgebiets wächst mit der Höhe des Gipfels; erwartete Zahl lokaler Optima $2^N/(N+1)$ bei $K = N-1$). Einzugsgebiete und
Mehrfachstart sind Lehrbuchstoff; diese Demo behauptet nichts Neues, sie führt die Zählung mit Zähleinheiten vor.
"""

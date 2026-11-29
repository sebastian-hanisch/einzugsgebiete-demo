# Einzugsgebiete: wohin führt ein Abstieg? – Streamlit-Demo

<!-- TODO nach dem Deploy: direkt hierher den Live-Link setzen (Leerzeile davor und danach):
**[→ Demo live ausprobieren](https://sebastianhanisch-einzugsgebiete-demo.streamlit.app/)** -->

Zweites Stück der Reihe **„Landschaften, Einstellung und Vergleich“** (Bereich Optimierung, Feld „Metaheuristiken und Suche“) in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Der Vorgänger `landschaft-messen-demo` misst die Rauigkeit einer Landschaft als eine Zahl und zeigt, dass diese Zahl auf der Rundtour für alle aufgezählten Instanzen gleicher Größe gleich ist. Diese Demo hebt die Annahme „eine Zahl für die ganze Landschaft beschreibt die Instanz“ auf: Sie zählt, **wohin ein Abstieg führt**, und findet zwischen Instanzen mit gleicher Rauigkeit sehr verschiedene Erfolge.

Fahrzeuge sind die **Rundtour** mit der 2-opt-Nachbarschaft und das **NK-Modell**. Für die quadratische Zuordnung sind Einzugsgebiete in der Demo `quadratische-zuordnung-demo` aus der Reihe zum Anordnen ausgezählt; das wird hier nicht wiederholt. Alle Instanzen sind erfunden (von Hand gesetzt oder Zufallszahlen aus SplitMix64), es gibt keine reale Datenquelle. Einzugsgebiete und Mehrfachstart sind Lehrbuchstoff; die Demo behauptet nichts Neues.

## Kernfrage

Wohin führt ein steilster Abstieg, wie groß ist das Einzugsgebiet des besten Optimums, und was sieht eine Stichprobe von Abstiegen davon?

Die Antwort in einem Absatz (steilster Abstieg von jedem Start, volle Nachbarschaft, 2-opt bzw. ein Bit je Schritt; Zähleinheit Instanz bzw. Start; je zwei getrennte Messreihen): Bei vollständig aufgezählten Rundtouren mit 7 bis 10 Städten gibt es im Mittel 1,3 bis 2,1 lokale Optima, der Erfolg liegt im Mittel bei 0,81 bis 0,94 und reicht bei 9 Städten doch von 0,352 bis 1,000 (240 Instanzen), obwohl die exakte Autokorrelation in allen dieselbe ist. Beim NK-Modell mit 16 Genen hat K = 4 im Mittel 171,7 bis 183,1 Einzugsgebiete, das größte fasst 5,7 bis 5,8 % der Starts, der Erfolg ist 4,4 bis 4,6 %; 100 Abstiege finden erwartet 32,4 bis 33,3 % (K = 4) bzw. 9,8 % (K = 8) der Optima, und die Schätzung Chao 1 liegt dann bei K = 8 beim 0,47- bis 0,62-Fachen der wahren Zahl. Eine andere Abstiegsregel (zufällig verbessernd statt steilster) verschiebt die Gebiete: der Erfolg sinkt im Mittel um 0,040 bis 0,088 (Rundtour, n = 7 bis 10) und um 0,051 bis 0,054 (NK, K = 2).

## Befunde und Korrekturen

Die Vormessung der Planung nutzte eigene Wegwerf-Skripte mit anderem Zufallsgenerator und anderen Instanzen. Im Bau wurde jede Zahl mit der gemeinsamen Basis der Reihe und SplitMix64 neu gemessen. Was sich verschoben hat:

| Punkt | Vormessung | Bau (diese README) | Grund |
|---|---|---|---|
| NK, N = 16: lokale Optima bei K = 2 / 4 / 8 | 24,7 / 126,2 / 761,1 | 29,9 bis 38,2 / 171,7 bis 183,1 / 896,2 bis 899,6 | Die Vormessung ließ jeden Beitrag an K **zufällig gewählten** weiteren Genen hängen, die gemeinsame Basis der Reihe nimmt die K **zyklisch folgenden**. Das gibt mehr lokale Optima (Gegenprobe beim Bau der ersten Demo der Reihe mit dem Skript der Vormessung: 130 und 777 mit zufälligen Genen, 170 und 892 mit benachbarten bei K = 4 und 8; nicht im Repo, nicht im Test, als Größenordnung zu lesen: eine Nachstellung mit anderen Instanzen ergab 127 und 760 gegen 172 und 900). |
| NK, N = 16: Erfolg bei K = 2 / 4 / 8 | 0,224 (zweite Rechnung 0,206) / 0,060 / 0,011 | 0,142 bis 0,155 / 0,044 bis 0,046 / 0,0079 bis 0,0083 | Folge der größeren Zahl von Optima: mehr und kleinere Gebiete, kleinerer Erfolg. Die Richtung aller Aussagen bleibt. |
| NK, K = 4: größtes Gebiet und zehn größte | 7,9 % und 41 % | 5,7 bis 5,8 % und 30 bis 32 % | wie oben |
| NK: gefunden nach 100 Abstiegen, K = 4 / 8 | 38,8 % / 11,3 % | 32,4 bis 33,3 % / 9,8 % | wie oben |
| Regel „zufällig verbessernd“, NK K = 2 | im Mittel um 0,035 schlechter, in 25 von 30 Landschaften | um 0,051 bis 0,054, in 27 und 27 von 30 | wie oben; die Richtung bleibt |
| Rundtour aufgezählt, n = 7 / 8 / 9 / 10: Erfolg | 0,940 / 0,897 / 0,846 / 0,863 | 0,912 bis 0,935 / 0,874 bis 0,894 / 0,863 bis 0,867 / 0,811 bis 0,873 | im Band; andere Instanzen und eine vierte Familie (Straßennetz) |
| Rundtour, Stichprobe gleichverteilt, n = 12 / 13 / 30 / 50 | 0,813 / 0,650 / 0,128 / 0,017 | 0,712 bis 0,780 / 0,668 bis 0,784 / 0,112 bis 0,154 / 0,005 bis 0,016 | Je Zelle nur 5 bzw. 4 Instanzen: die Mittel streuen (kleinster und größter Erfolg einer Instanz bei n = 12: 0,206 und 1,000). Bei n = 30 und 50 ist die Referenz hier die beste Tour **derselben** Stichprobe. |
| Rundtour n = 10 | in der App auf Knopfdruck | nur in der eingefrorenen Messung | 181440 Touren je Instanz; die Aufzählung einer Instanz mit beiden Regeln kostete beim Bau etwa 2 Sekunden (eine Messung auf dem Baurechner), zu viel für viele Instanzen in der App. |
| NK mit N = 18 | Preset mit Fortschrittsanzeige | gestrichen, N höchstens 16 | Rechenzeit |
| Familien | Regler „Familie“, drei Familien | vier Familien der gemeinsamen Basis gleichzeitig | Die Basis bringt die Familie „Straßennetz“ mit. |
| Experiment 3 live | Stichprobe bei n = 12, 13, 30, 50 je Familie | eine gleichverteilte Instanz bei n = 12, 20, 30 oder 50 | Die Messreihe über Familien und Instanzen steht in der eingefrorenen Messung; live bleibt eine Instanz, damit ein Klick wenige Sekunden kostet. |

Kein Befund der Planung hat sich umgedreht. Die Zahlen der Demo `hill-climbing-demo` (Mehrfachstart bei 60 Städten), auf die die Planung verweist, sind hier nicht übernommen.

## Modell

**Landschaft.** Zustände, eine Nachbarschaft und ein Wert je Zustand. Rundtour: alle (n−1)!/2 Touren, Nachbarn sind die n(n−3)/2 Touren, die durch Umdrehen eines Abschnitts entstehen (2-opt), der Wert ist die Tourlänge (kleiner ist besser). NK-Modell: alle 2^N Bitfolgen, Nachbarn unterscheiden sich in einem Bit, der Wert ist die Fitness (größer ist besser); Beitrag i hängt am Gen i und an den K zyklisch folgenden Genen, die Beiträge sind gleichverteilt in [0, 1). Das Wort „Abstieg“ steht für beide Richtungen.

**Steilster Abstieg.** Vom Start zum besten Nachbarn, solange er strikt besser ist (relative Toleranz 1e−12); bei Gleichstand unter den besten gilt der erste in fester Reihenfolge. **Lokales Optimum:** kein Nachbar ist strikt besser. **Einzugsgebiet** eines Optimums: alle Starts, deren Abstieg dort endet; Start ist **jeder** Zustand. **Erfolg:** Anteil der Starts, die ein globales Optimum erreichen. **Effektive Zahl der Optima:** 1/Σp², p = Anteil der Starts je Gebiet.

**Zufällig verbessernd** (zweite Regel): gleichverteilt unter den strikt besseren Nachbarn. Das Einzugsgebiet wird zu einer Wahrscheinlichkeit je Start, exakt gerechnet (ohne Würfeln). Eine „erste Verbesserung“ in fester Zugreihenfolge ist eine andere Regel und hier nicht gemessen.

**Mehrfachstart.** Bei Erfolg p erreicht mindestens einer von k unabhängigen Zufallsstarts das Beste mit Wahrscheinlichkeit 1 − (1 − p)ᵏ; erwartet werden 1/p Starts bis zum ersten Treffer; die erwartete Zahl verschiedener gefundener Optima ist Σ (1 − (1 − p_β)ᵏ) über die Gebiete β. **Chao 1** (Chao 1984, Scandinavian Journal of Statistics 11, S. 265–270) schätzt die Zahl der Optima aus einer Stichprobe: beobachtete Zahl plus f₁²/(2·f₂) mit f₁ Einzelfunden und f₂ Doppelfunden.

**Budget und Zählweise.** Budget-Einheit der Reihe ist die Auswertung (ein bewerteter Nachbar). Gezählt wird „voll“, wie in der gemeinsamen Basis der Reihe: die Bewertung der Startlösung zählt 1, jeder Schritt bewertet alle M Nachbarn, auch der letzte ohne Verbesserung; ein steilster Abstieg mit s Schritten kostet 1 + (s + 1) · M Auswertungen. Alle Formeln stehen im 📐-Expander der App.

**Instanzen.** Rundtouren aus der gemeinsamen Basis der Reihe: ganzzahlige Koordinaten 0 bis 9999, vier Familien (gleichverteilt, geclustert, Gitter mit Rauschen, Straßennetz). Handbeispiele: ein Würfel mit den Fitnesswerten 1, 2, 3, 8, 4, 5, 7, 6 für die Zustände 0 bis 7 und zwei Abstandsmatrizen für fünf Städte.

## Methodik

- **Aufzählung:** Tabelle der Nachbarn je Zustand, bester Nachbar je Zustand, dann rücken alle Starts gleichzeitig je Runde einen Schritt vor, bis keiner sich mehr bewegt.
- **Zufällig verbessernd:** P = 1 im globalen Optimum, 0 in jedem anderen lokalen Optimum, sonst das Mittel über die besseren Nachbarn; wiederholt, bis sich nichts mehr ändert.
- **Stichprobe ohne Aufzählung** (n ab 12): steilste 2-opt-Abstiege von Zufallstouren. Referenz bei n = 12 und 13 ist die bewiesen kürzeste Tour (Bellman-Held-Karp, dynamische Programmierung über Teilmengen; Bellman 1962, Journal of the ACM 9, S. 61–63, und Held und Karp 1962, Journal of the SIAM 10, S. 196–210), bei n = 30 und 50 die beste Tour derselben Stichprobe (**beste bekannte Tour, nicht bewiesen optimal**).
- **Eingefrorene Messung** (`ezg_messung.json`, erzeugt von `tools/ezg_make_messung.py`, Stand 2026-11-21): zwei getrennte Messreihen A und B (laufende Nummern der Instanzen ab 0 bzw. ab 1000). Die Tabellen nennen beide als Band „kleiner bis größer“.

## Befunde (gemessen, keine Behauptungen)

### Handbeispiele (exakt)

- **Würfel:** lokale Optima sind die Zustände 3 und 6, die Einzugsgebiete {1, 2, 3, 5, 7} und {0, 4, 6}; Erfolg 5/8, effektive Zahl 32/17. Mit der Regel „zufällig verbessernd“ ist die Wahrscheinlichkeit, das Beste zu erreichen, je Start 1/2, 3/4, 1/2, 1, 1/4, 1/2, 0, 1/2, der Erfolg 1/2.
- **Mehrfachstart am Würfel:** mindestens ein Treffer in 1, 2, 3 Starts mit Wahrscheinlichkeit 5/8, 55/64, 485/512; erwartete Zahl verschiedener gefundener Optima 1, 47/32, 109/64.
- **Fünf Städte:** Von Hand gesetzte ganzzahlige Matrizen, keine Messung. Bei fünf Städten gibt es (5−1)!/2 = 12 Touren. Matrix A hat zwei lokale Optima mit Gebieten von 10 und 2 Touren (Erfolg 5/6, zufällig verbessernd 1/2), Matrix B eines mit allen 12 Touren (Erfolg 1). Beide haben dieselbe exakte Autokorrelation 1/5.

### Rundtour, aufgezählt (2-opt, steilster Abstieg von allen Touren; vier Familien)

| n | Instanzen je Messreihe | lokale Optima (Mittel) | größte Zahl | Erfolg (Mittel) | kleinster Erfolg | Instanzen mit Erfolg unter 0,5 | globales Optimum hat das größte Gebiet | Auswertungen je Abstieg |
|---|---|---|---|---|---|---|---|---|
| 7 | 120 | 1,27 bis 1,38 | 4 | 0,912 bis 0,935 | 0,436 bis 0,489 | 1 und 2 | 120 und 118 von 120 | 57 bis 58 |
| 8 | 120 | 1,55 bis 1,62 | 6 | 0,874 bis 0,894 | 0,361 bis 0,540 | 5 und 0 | 119 und 120 von 120 | 99 |
| 9 | 120 | 1,72 bis 1,74 | 4 | 0,863 bis 0,867 | 0,352 bis 0,407 | 5 und 4 | 117 und 118 von 120 | 157 |
| 10 | 40 | 2,02 bis 2,15 | 9 | 0,811 bis 0,873 | 0,330 bis 0,419 | 3 und 6 | 40 und 37 von 40 | 235 |

- **Der Erfolg schwankt, die Autokorrelation nicht:** bei n = 9 reicht der Erfolg über 240 Instanzen von 0,352 bis 1,000; die exakte Autokorrelation ist in allen 0,7037. Dieser Wert folgt aus der Formel für 2-opt und hängt bei der Rundtour nur von n ab (Funktion `formel_2opt(n)` in `ezg_route.py`), nicht von den Entfernungen; er ist keine Messung der Instanzen. Warum der Erfolg bei gleicher Autokorrelation so streut, ist nicht untersucht; die Autokorrelation beantwortet eine andere Frage als das Einzugsgebiet.
- **Das globale Optimum hat fast immer das größte Einzugsgebiet:** in 789 von 800 Instanzen (n = 7 bis 10, beide Messreihen). Davon haben 463 nur ein Optimum, dort gilt das von selbst; unter den übrigen 337 Instanzen mit mindestens zwei Optima hat das globale Optimum in 326 das größte Gebiet (abgeleitet aus der Messung: 789 − 463).
- **Wenige Optima:** genau ein Optimum haben bei n = 9 115 von 240 Instanzen. Die Aufzählung zeigt den leichten Fall.
- **Kein Gleichstand:** in keiner der 800 Instanzen waren die zwei besten Nachbarn irgendeiner Tour gleich gut; die Regel „der erste in fester Reihenfolge“ kam nicht zum Zug.
- **Abstiege sind kurz:** im Mittel 3,0 bis 5,7 Schritte, höchstens 12.

### Rundtour als Stichprobe (steilste 2-opt-Abstiege von Zufallstouren)

| n | Familie | Instanzen | Abstiege je Instanz | Referenz | Erfolg (Mittel) | verschiedene Endpunkte (Mittel) | Auswertungen je Abstieg |
|---|---|---|---|---|---|---|---|
| 12 | gleichverteilt | 5 | 2000 | Bellman-Held-Karp (bewiesen) | 0,712 bis 0,780 | 3 bis 4 | 454 |
| 12 | geclustert | 5 | 2000 | Bellman-Held-Karp (bewiesen) | 0,584 bis 0,624 | 3 bis 8 | 450 bis 459 |
| 12 | Gitter mit Rauschen | 5 | 2000 | Bellman-Held-Karp (bewiesen) | 0,456 bis 0,540 | 10 | 419 bis 424 |
| 12 | Straßennetz | 5 | 2000 | Bellman-Held-Karp (bewiesen) | 0,827 bis 0,859 | 2 | 473 bis 476 |
| 13 | gleichverteilt | 5 | 2000 | Bellman-Held-Karp (bewiesen) | 0,668 bis 0,784 | 3 bis 6 | 600 bis 620 |
| 13 | geclustert | 5 | 2000 | Bellman-Held-Karp (bewiesen) | 0,598 bis 0,671 | 4 bis 7 | 609 bis 623 |
| 13 | Gitter mit Rauschen | 5 | 2000 | Bellman-Held-Karp (bewiesen) | 0,409 bis 0,439 | 8 bis 9 | 566 bis 571 |
| 13 | Straßennetz | 5 | 2000 | Bellman-Held-Karp (bewiesen) | 0,820 bis 0,862 | 2 | 642 bis 643 |
| 30 | gleichverteilt | 5 | 2000 | beste bekannte Tour (nicht bewiesen) | 0,112 bis 0,154 | 316 bis 330 | 10382 bis 10396 |
| 30 | geclustert | 5 | 2000 | beste bekannte Tour (nicht bewiesen) | 0,067 bis 0,181 | 142 bis 317 | 10656 bis 11032 |
| 30 | Gitter mit Rauschen | 5 | 2000 | beste bekannte Tour (nicht bewiesen) | 0,015 bis 0,020 | 1005 bis 1170 | 9547 bis 9658 |
| 30 | Straßennetz | 5 | 2000 | beste bekannte Tour (nicht bewiesen) | 0,320 bis 0,536 | 37 bis 46 | 11186 bis 11217 |
| 50 | gleichverteilt | 4 | 500 | beste bekannte Tour (nicht bewiesen) | 0,005 bis 0,016 | 412 bis 463 | 54566 bis 55154 |
| 50 | geclustert | 4 | 500 | beste bekannte Tour (nicht bewiesen) | 0,013 bis 0,040 | 325 bis 424 | 57181 bis 57638 |
| 50 | Gitter mit Rauschen | 4 | 500 | beste bekannte Tour (nicht bewiesen) | 0,003 | 497 bis 498 | 51054 bis 51366 |
| 50 | Straßennetz | 4 | 500 | beste bekannte Tour (nicht bewiesen) | 0,098 bis 0,261 | 89 bis 155 | 58602 bis 59623 |

- Bei n = 12 und 13 fand die Stichprobe in allen 80 Instanzen die bewiesen kürzeste Tour (2000 Abstiege je Instanz).
- Bei n = 50 und der Familie „Gitter mit Rauschen“ enden von 500 Abstiegen im Mittel 497 bis 498 an verschiedenen Endpunkten: die Stichprobe ist gesättigt, die Zahl der Optima ist nur eine Untergrenze, und der Anteil von 0,003 heißt nur, dass die beste Tour ein- oder zweimal vorkam.
- **Kosten** (gleichverteilt, voll gezählt): ein Abstieg kostet im Mittel 600 bis 620 (n = 13), 10382 bis 10396 (n = 30) und 54566 bis 55154 (n = 50) Auswertungen. Rechnerisch, als Quotient zweier Mittelwerte und nicht als gemessener Lauf, sind das bei n = 30 etwa 67000 bis 93000 Auswertungen bis zum ersten Treffer.

### NK-Modell, aufgezählt (N = 16, zweimal 30 Landschaften je K, steilster Anstieg von allen 65536 Zuständen)

| K | lokale Optima (Mittel) | Erfolg (Mittel) | Erfolg kleinster bis größter | größtes Gebiet | zehn größte Gebiete | effektive Zahl | Spearman Höhe gegen Größe |
|---|---|---|---|---|---|---|---|
| 1 | 8,6 | 0,3652 bis 0,4074 | 0,1113 bis 1,0000 | 0,384 bis 0,416 | 0,960 bis 0,973 | 4,9 bis 5,1 | 0,73 bis 0,80 |
| 2 | 29,9 bis 38,2 | 0,1425 bis 0,1552 | 0,0349 bis 0,5867 | 0,163 bis 0,190 | 0,701 bis 0,784 | 12,6 bis 16,0 | 0,81 bis 0,83 |
| 4 | 171,7 bis 183,1 | 0,0440 bis 0,0462 | 0,0114 bis 0,1697 | 0,057 bis 0,058 | 0,297 bis 0,317 | 58,9 bis 64,3 | 0,83 bis 0,84 |
| 8 | 896,2 bis 899,6 | 0,0079 bis 0,0083 | 0,0024 bis 0,0274 | 0,012 bis 0,014 | 0,085 bis 0,087 | 344,8 bis 352,7 | 0,86 |
| 15 | 3856,9 bis 3859,4 | 0,0007 | 0,0003 bis 0,0020 | 0,002 | 0,016 bis 0,017 | 2118,8 bis 2126,9 | 0,85 |

Erwarteter Anteil der gefundenen verschiedenen Optima nach k Abstiegen von Zufallsstarts (exakt aus den Gebietsgrößen, Mittel über 30 Landschaften):

| K | nach 10 Abstiegen | nach 100 Abstiegen | nach 1000 Abstiegen | nach 10000 Abstiegen |
|---|---|---|---|---|
| 1 | 65,1 bis 67,3 % | 95,3 bis 95,5 % | 99,7 bis 99,9 % | 100,0 % |
| 2 | 23,0 bis 29,4 % | 69,6 bis 74,7 % | 96,1 bis 96,7 % | 99,9 % |
| 4 | 5,2 bis 5,5 % | 32,4 bis 33,3 % | 79,7 bis 80,1 % | 98,5 % |
| 8 | 1,1 % | 9,8 % | 49,5 % | 92,3 bis 92,4 % |
| 15 | 0,3 % | 2,5 % | 21,0 % | 75,5 bis 75,6 % |

- **Höhe und Größe:** Die Rangkorrelation zwischen der Höhe eines Gipfels und der Größe seines Einzugsgebiets liegt in den 10 Zellen (5 K × 2 Messreihen) bei 0,73 bis 0,86 (Mittel über die Landschaften mit mindestens 3 Optima; bei K = 1 sind das 26 und 29 von 30). Tomassini, Vérel und Ochoa (arXiv 1207.4442) berichten denselben Zusammenhang; die Form der Größenverteilung ist hier nicht geprüft.
- **K legt die Zahl der Optima nur im Mittel fest:** bei K = 1 haben die 60 Landschaften zwischen 1 und 24 Optima (Spanne dieser Stichprobe, keine Grenze).
- **Bei K = 8** ist der Erfolg 0,0079 bis 0,0083: rechnerisch braucht es 1/p, etwa 121 bis 126 Zufallsstarts bis zum ersten Treffer (Quotient aus dem mittleren Erfolg; je Landschaft gemittelt sind es etwa 160 bis 164, weil p zwischen den Landschaften stark streut; diese Zahl ist eine einmalige Nachrechnung beim Bau, nicht in der eingefrorenen Messung und nicht im Test).

### Stichprobe gegen Aufzählung (N = 16; je Zelle zweimal 20 Landschaften × 100 Stichproben)

| K | Abstiege k | wahre Zahl der Optima (Mittel) | gefunden (Mittel) | Chao 1 (Mittel) | Chao 1 durch wahre Zahl, kleinstes bis größtes Instanzmittel |
|---|---|---|---|---|---|
| 4 | 100 | 176,5 bis 184,6 | 56,8 bis 58,4 | 113,1 bis 116,1 | 0,57 bis 0,73 |
| 4 | 1000 | 176,5 bis 184,6 | 140,2 bis 145,8 | 161,4 bis 168,7 | 0,88 bis 0,96 |
| 8 | 100 | 894,1 bis 895,4 | 87,7 bis 87,9 | 466,6 bis 473,3 | 0,47 bis 0,62 |
| 8 | 1000 | 894,1 bis 895,4 | 442,9 bis 443,6 | 669,1 bis 670,6 | 0,73 bis 0,77 |

Chao 1 unterschätzt in allen acht Zellen: bei K = 8 und 100 Abstiegen liegt die Schätzung beim 0,47- bis 0,62-Fachen der wahren Zahl, bei K = 4 beim 0,57- bis 0,73-Fachen; nach 1000 Abstiegen beim 0,73- bis 0,77-Fachen (K = 8) bzw. 0,88- bis 0,96-Fachen (K = 4). Die Zahl verschiedener Endpunkte ist eine Untergrenze für die Zahl der Optima; Chao 1 liegt hier im Mittel darunter, einzelne Stichproben können die wahre Zahl überschreiten (in einer einmaligen Nachrechnung beim Bau, die nicht in der eingefrorenen Messung und nicht im Test steht, bei K = 4 und 1000 Abstiegen etwa 9 bis 10 % der Stichproben; gleiches Stichprobenverfahren wie in der Messung, also keine unabhängige Prüfung).

### Die Regel ändert die Gebiete (beide Regeln exakt)

| n | Erfolg steilster Abstieg | Erfolg zufällig verbessernd | Differenz (Mittel) | zufällig verbessernd schlechter / gleich / besser (Instanzen, Messreihe A; B) |
|---|---|---|---|---|
| 7 | 0,912 bis 0,935 | 0,860 bis 0,895 | −0,053 bis −0,040 | 27 / 90 / 3; 36 / 79 / 5 |
| 8 | 0,874 bis 0,894 | 0,800 bis 0,822 | −0,074 bis −0,072 | 49 / 70 / 1; 45 / 70 / 5 |
| 9 | 0,863 bis 0,867 | 0,779 bis 0,792 | −0,088 bis −0,071 | 65 / 52 / 3; 53 / 63 / 4 |
| 10 | 0,811 bis 0,873 | 0,742 bis 0,800 | −0,073 bis −0,069 | 18 / 21 / 1; 22 / 18 / 0 |

| K | Erfolg steilster Anstieg | Erfolg zufällig verbessernd | Differenz (Mittel) | zufällig verbessernd schlechter / gleich / besser (von 30, Messreihe A; B) |
|---|---|---|---|---|
| 1 | 0,3652 bis 0,4074 | 0,2355 bis 0,2828 | −0,1297 bis −0,1246 | 27 / 2 / 1; 27 / 0 / 3 |
| 2 | 0,1425 bis 0,1552 | 0,0913 bis 0,1009 | −0,0542 bis −0,0511 | 27 / 0 / 3; 27 / 0 / 3 |
| 4 | 0,0440 bis 0,0462 | 0,0325 bis 0,0326 | −0,0136 bis −0,0114 | 29 / 0 / 1; 27 / 0 / 3 |
| 8 | 0,0079 bis 0,0083 | 0,0062 bis 0,0064 | −0,0019 bis −0,0017 | 28 / 0 / 2; 28 / 0 / 2 |
| 15 | 0,0007 | 0,0004 bis 0,0005 | −0,0002 | 28 / 0 / 2; 29 / 0 / 1 |

„Zufällig verbessernd“ ist nicht immer schlechter: bei der Rundtour ist die Regel in 22 von 800 Instanzen besser, beim NK-Modell in 21 von 300 Landschaften. „Gleich“ sind bei der Rundtour genau die Instanzen mit nur einem Optimum (in jeder der acht Zellen; bei zwei oder mehr Optima war „zufällig verbessernd“ nie gleich). Warum der steilste Abstieg im Mittel vorn liegt, ist nicht gemessen.

### Zahl → Test

| Zahl oder Aussage | Test | Art |
|---|---|---|
| Handbeispiele (Gebiete, 5/8, 32/17, Wahrscheinlichkeiten je Start, 55/64, 485/512, 47/32, 109/64, Chao 1 = 6 und 7, Matrix A und B) | `tests/test_handbeispiele.py` | exakt (Brüche und ganze Zahlen, Demo auf 1e−12) |
| Zählregel der Auswertungen: 1 für die Startlösung plus (Schritte + 1) · M (Würfel: 4, 7 und 10 Auswertungen für die Starts 3, 1 und 5; Mittel 7) | `tests/test_zaehlung.py` | exakt (Handzählung und zählende Schleife) |
| Tabellen dieser README | `tests/test_claims.py::test_tabellen_der_readme_stammen_aus_der_messung` | wortgleich aus `ezg_messung.json` |
| Zahlen im Fließtext dieser README | `tests/test_claims.py` (je Aussage ein Test) | aus `ezg_messung.json` abgeleitet |
| `ezg_messung.json` selbst, Teile: Rundtour n = 7 und 8, NK mit K = 4, eine Stichprobe bei n = 12, Chao 1 bei K = 4 | `tests/test_messung.py` | neu gerechnet; Zählungen exakt, Gleitkomma relativ 1e−9, Stichproben als Band |
| `ezg_messung.json` vollständig | `python tools/ezg_make_messung.py --check` | Messung dieser README, nicht in der Testsuite (mehrere Minuten; mit `--teil` einzeln) |
| Zahlen der Spalte „Vormessung“ und die Gegenprobe 130 / 777 gegen 170 / 892 | – | Angaben der Planung bzw. einmalige Messung beim Bau (als Größenordnung), nicht im Test |
| „etwa 160 bis 164“ Zufallsstarts bei K = 8 (Mittel von 1/p je Landschaft) und „etwa 9 bis 10 %“ der Stichproben mit Chao 1 über der wahren Zahl (K = 4, 1000 Abstiege) | – | einmalige Nachrechnung beim Bau, nicht in der eingefrorenen Messung, nicht im Test |
| Rechenzeiten | – | einmalige Messung auf dem Baurechner, nicht im Test |

## Ehrliche Grenzen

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

Weitere Grenzen:

- Die Mittel über 30 Landschaften bzw. 5 Instanzen streuen; deshalb stehen überall zwei Messreihen als Band. Der Erfolg je Instanz ist schief verteilt (wenige Instanzen mit sehr kleinem Erfolg).
- Der Zusammenhang zwischen Höhe und Größe ist nur für das NK-Modell gemessen, nicht für die Rundtour (dort gibt es bei n ≤ 10 zu wenige Optima je Instanz).

## 🚧 Bewusst nicht enthalten / nicht gemessen

- **Rundtouren mit 14 bis 29 Städten** in der eingefrorenen Messung (die App rechnet n = 20 für eine Instanz) und eine bewiesene Referenz ab 14 Städten.
- **Erste Verbesserung in fester Zugreihenfolge, Seitwärtsschritte, Nachbarlisten und Warteschlange:** Die Einzugsgebiete sind nur für die volle 2-opt-Nachbarschaft und die zwei genannten Regeln gezählt.
- **Andere Nachbarschaften** (Or-opt, 3-opt) und ihre Gebiete.
- **NK mit N = 14 und N = 18** und die Form der Größenverteilung (fällt sie exponentiell?).
- **Plateaus und Gleichstände:** Landschaften mit groben oder ganzzahligen Werten, in denen der Endpunkt an der Gleichstandsregel hängt.
- **Die quadratische Zuordnung** als drittes Fahrzeug (steht in `quadratische-zuordnung-demo`).
- **Ob ein Merkmal dieser Demo bei der Wahl eines Verfahrens hilft:** nicht geprüft, nicht gesichert.
- **PDF-Export.**

## Tests

**332 Tests** (`pytest --collect-only -q tests`), Laufzeit lokal rund 250 Sekunden mit zwei Prozessen (eine Messung unter Last, nicht im Test). Keine Mutationstests.

| Datei | Tests | Inhalt |
|---|---|---|
| `tests/test_handbeispiele.py` | 13 | Handbeispiele als exakte Tests (Brüche, ganze Zahlen, Aufzählung aller Startfolgen) |
| `tests/test_oracle_einzugsgebiete.py` | 48 | Orakel: ausgeschriebene Abstiegsschleife je Start, Prüfung aller Nachbarn, lineares System (I − Q)P = R, Würfeln im Band von 4 Standardfehlern, alle Permutationen gegen Bellman-Held-Karp, Abstieg ohne Aufzählung gegen die aufgezählte Landschaft, scipy für die Rangkorrelation |
| `tests/test_eigenschaften.py` | 128 | Eigenschaften (Skalieren, Verschieben, Umbenennen, Spiegeln, Grenzen des Erfolgs, Summe der Wahrscheinlichkeiten) und Randfälle (konstante Landschaft, zwei Optima, Gleichstand, Toleranz, N = 1, n = 4) |
| `tests/test_zaehlung.py` | 7 | Zähltest: Auswertungen eines Abstiegs (1 für den Start, dann alle Nachbarn je Schritt) gegen die Handzählung und gegen eine zählende Schleife |
| `tests/test_basis.py`, `tests/test_rng.py` | 24 | Kopie-Test der gemeinsamen Basis gegen `tests/data/basis_eingefroren.json`, Kopien aus der ersten Demo der Reihe, blockweiser Zufallsstrom |
| `tests/test_messung.py` | 10 | eingefrorene Messung in Teilen neu gerechnet |
| `tests/test_claims.py` | 18 | Zahlen und Tabellen dieser README gegen die Messung, Testzahl, Pflichtabschnitte |
| `tests/test_verdicts.py` | 15 | jede Schwelle und jede Zahl der Verdikt-Texte an handgesetzten Werten |
| `tests/test_app_demo.py`, `tests/test_app.py` | 19 | AppTest: je Preset die erwarteten Verdikt-Zeilen, Regler, Ränder, jeder Button, jeder Regler am Minimum und Maximum |
| `tests/test_layout.py`, `tests/test_presets.py` | 35 | Schnellstart in der Seitenleiste, fester Kopf, Hervorhebung, Permalink (Begrenzen, Einrasten), abhängige Grenzen |
| `tests/test_footer.py`, `tests/test_runtime_imports.py`, `tests/test_modul_frisch.py` | 10 | Footer, Laufzeit-Importe, Neuladen der Hilfsmodule |

Im Browser sind die Abbildungen und der feste Kopf nicht durch Tests gedeckt (AppTest sieht nur die Daten der Abbildungen).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App (Aufbau nach DEMO-PLAYBOOK §2) |
| `ezg_basis.py` | unveränderte Kopie der gemeinsamen Basis der Reihe (Instanzfamilien, Seeds, NK-Tabellen, Zählregeln) |
| `ezg_rng.py` | unveränderte Kopie des SplitMix64-Generators |
| `ezg_rngblock.py`, `ezg_nk.py`, `ezg_route.py` | Kopien aus `landschaft-messen-demo` (blockweiser Zufallsstrom, NK-Modell, Aufzählung der Touren und Zugtabellen) |
| `ezg_basins.py` | Kern: bester Nachbar, Abstiege von allen Starts, Einzugsgebiete, zufällig verbessernd, Mehrfachstart, Chao 1, Abstieg ohne Aufzählung |
| `ezg_scenario.py` | Handbeispiele, Instanzen, Bellman-Held-Karp |
| `ezg_evaluation.py` | Auswertungen der Experimente, Tabellen, Verdikte als reine Funktionen |
| `ezg_messung.json` | eingefrorene Messung (Quelle und Stand je Teil) |
| `ezg_constants.py`, `ezg_presets.py`, `ezg_layout.py`, `ezg_texts.py`, `ezg_visualization.py` | Regler-Grenzen und Presets, Permalink, fester Kopf, feste Texte, Abbildungen |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `tools/ezg_make_messung.py` | erzeugt und prüft `ezg_messung.json` |
| `tests/` | siehe Abschnitt „Tests“ |

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).

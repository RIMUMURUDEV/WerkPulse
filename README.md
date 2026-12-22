# WerkPulse

Wie viele Fehlalarme sind vertretbar, um fünf weitere technische Ausfälle zu erkennen? Drei simulierte Anlagen liefern dafür 540 Schichten.

| Warnschwelle | Erkannte Ausfälle | Fehlalarme | Übersehen |
|---|---:|---:|---:|
| 10 % | 10 | 34 | 3 |
| 20 % | 5 | 11 | 8 |

## Start
WerkPulse.html lokal öffnen. Im Browser Anlage, Kosten und Warnschwelle ändern. Über Drucken als PDF sichern.
Für die Neuberechnung im Projektordner mit Python 3.12:

    python -m pip install -r requirements.txt
    python analyse.py
    python -m unittest -v

Alternativ mit Docker:

    docker build -t werkpulse .
    docker run --rm -p 127.0.0.1:8000:8000 werkpulse

Dann http://localhost:8000/WerkPulse.html öffnen.

## Methode

Drei Anlagen, je eine Schicht pro Tag. Ein verborgener Verschleißwert steigt zufällig bis zur Reparatur. Temperatur und Schwingung enthalten Messrauschen. Je Schicht gibt es höchstens einen Stopp. SQLite bildet aus dem Stoppgrund die Zielvariable. Die logistische Regression nutzt ausschließlich die beiden Startmesswerte. Tage 1–120 dienen zum Lernen, 121–180 zum Vergleich. test.csv enthält die Testdaten. Die Prüfungen in analyse.py testen Umfang, Schlüssel, Ziel und Wertebereich.

## Grenzen

Wer nie warnt, übersieht alle 13 Defekte bei null Fehlalarmen. Bei 10 % werden 10 erkannt, 34 Warnungen sind falsch. Bei 20 % sind es 5 Treffer und 11 Fehlalarme. Welche Schwelle sinnvoll ist, hängt von den Kosten einer Kontrolle und der Wirksamkeit einer Reparatur ab. Die Modellkosten bewerten alle Stillstände, keine Einsparungen. Die Schwellen sind explorativ verglichen. Für einen Einsatz wären unabhängige reale Daten nötig.

Keine BMW-Daten oder Verbindung zur BMW AG.

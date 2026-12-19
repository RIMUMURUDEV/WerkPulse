"""Reproduzierbare Schichtsimulation. Eine Zeile je Anlage und Tag."""
from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def simulation():
    rng = np.random.default_rng(42)
    daten = []
    for anlage in ['Presse', 'Roboter', 'Förderband']:
        verschleiss = 0.1
        for tag in range(1, 181):
            verschleiss += rng.uniform(.015, .105)
            # Sensorwerte zu Beginn, Ausfall erst im Verlauf der Schicht
            temp = 55 + 19*verschleiss + rng.normal(0, 5)
            vib = 2 + 4*verschleiss + rng.normal(0, .8)
            defekt = rng.random() < 1/(1+np.exp(9-9*verschleiss))
            grund = 'Technik' if defekt else rng.choice(['Material','Umrüstung','Kein Stopp'],p=[.12,.18,.7])
            minuten = int(rng.integers(40,151)) if defekt else (0 if grund=='Kein Stopp' else int(rng.integers(5,41)))
            daten.append([tag, anlage, round(temp,2), round(vib,2), grund, minuten])
            if defekt:
                verschleiss = 0
    return pd.DataFrame(daten, columns=['Tag','Anlage','Grad','Schwingung','Grund','Minuten'])

def auswertung():
    df = simulation()
    with sqlite3.connect(':memory:') as db:
        df.to_sql('schichten', db, index=False)
        df = pd.read_sql('SELECT *, (Grund=?) AS Ausfall FROM schichten ORDER BY Tag, Anlage', db, params=("Technik",))
    x = df[['Grad','Schwingung']]
    lern = df.Tag <= 120
    modell = make_pipeline(StandardScaler(), LogisticRegression())
    modell.fit(x[lern], df.Ausfall[lern])
    test = df[~lern].copy()
    test['Risiko'] = modell.predict_proba(x[~lern])[:,1].round(5)
    return test

if __name__ == '__main__':
    test = auswertung()
    assert len(test)==180 and test.Tag.min()==121 and test.Tag.max()==180
    assert test.Risiko.between(0,1).all() and not test.duplicated(['Tag','Anlage']).any()
    assert (test.Ausfall == (test.Grund=='Technik')).all()
    test.to_csv('test.csv',index=False)
    for grenze in [.1,.2,.4]:
        alarm = test.Risiko >= grenze
        print(grenze, alarm.sum(), test.Ausfall[alarm].sum(),test.Ausfall.sum())
    print(test.groupby('Grund').Minuten.sum())
    Path('WerkPulse.html').write_text(Path('vorlage.html').read_text().replace('DATEN_JSON',test.to_json(orient='records')))

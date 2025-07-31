import sys
import os

# src-Verzeichnis zum Suchpfad hinzufügen
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))
from data_io import process_all_files
from data_io import generate_characteristic_data
from plotting.time_series import plot_time_series
from plotting.characteristic import plot_characteristic

import pprint

# Beispiel-Spaltenbeschreibung (nur ein Auszug – ergänze bei Bedarf)
kennfeld_config = {
    "name": "Kennfeld Turbine",
    "filename_pattern": r"brk(\d+)_thr(\d+)",
    "variable_labels": {
        "brk": {"de": "Bremskraft", "en": "Brake force", "unit": "%"},
        "thr": {"de": "Schubhebelstellung", "en": "Throttle", "unit": "%"}
    },
    "column_metadata": {
        "p_Bk": {"de": "Bremsdruck", "en": "Brake pressure", "unit": "bar"},
        "delta_p": {"de": "Druckdifferenz", "en": "Pressure difference", "unit": "bar"},
        "m_Br": {"de": "Massenstrom", "en": "Mass flow", "unit": "kg/h"},
        "T_t5_ro": {"de": "Temp. oben rechts", "en": "T top right", "unit": "°C"},
        "n1": {"de": "Drehzahl 1", "en": "Speed 1", "unit": "1/min"},
        "n2": {"de": "Drehzahl 2", "en": "Speed 2", "unit": "1/min"},
        "Q": {"de": "Drehmoment", "en": "Torque", "unit": "Nm"},
        "P": {"de": "Leistung", "en": "Power", "unit": "kW"},
        "T_tank" : {"de": "Wassertemperatur Tank", "en": "Water Temperature Tank", "unit": "°C"}
    # weitere Spalten bei Bedarf ...
    }
}

# Verzeichnisse anpassen
input_dir = "data/raw"             # Hier liegen deine CSV-Dateien
output_dir = "data/processed/time_series"      # Ziel für feather + xlsx
sampling_rate_hz = 50.0            # Messrate in Hz (hier z. B. 50)

# Aufruf der Verarbeitung
all_meta = process_all_files(
    input_dir=input_dir,
    sampling_rate_hz=sampling_rate_hz,
    config=kennfeld_config,
    output_dir=output_dir,
    verbose=True
)

# Ausgabe der Ergebnisse
print("\nVerarbeitung abgeschlossen.")
print(f"Insgesamt verarbeitet: {len(all_meta)} Dateien")
print("Beispiel-Metadaten:")
pprint.pprint(all_meta[0] if all_meta else "Keine Daten gefunden.")

plot_time_series(
    feather_file="data/processed/time_series/feather/05_brk15_thr30.feather",
    columns=["P"],
    config=kennfeld_config,
    show=True,
    save_path="plots/zeitreihe_05.png",
    y_limits=(0,20)
)

char_df = generate_characteristic_data(
    feather_dir="data/processed/time_series/feather",
    group_by_param="thr",
    value_columns=["n1", "P"],
    config=kennfeld_config
)
print(char_df)

plot_characteristic(
    data_path="data/characteristics/characteristic_by_thr.feather",
    x_param="n1",
    y_columns="P",
    config=kennfeld_config,
    save_path="plots/kennlinie_thr.png"
)
from data_io import process_all_files
import pprint

# Beispiel-Spaltenbeschreibung (nur ein Auszug – ergänze bei Bedarf)
column_metadata = {
    "p_Bk": {"de": "Bremsdruck", "en": "Brake pressure", "unit": "bar"},
    "delta_p": {"de": "Druckdifferenz", "en": "Pressure difference", "unit": "bar"},
    "m_Br": {"de": "Massenstrom", "en": "Mass flow", "unit": "kg/h"},
    "T_t5_ro": {"de": "Temp. oben rechts", "en": "T top right", "unit": "°C"},
    "n1": {"de": "Drehzahl 1", "en": "Speed 1", "unit": "1/min"},
    "n2": {"de": "Drehzahl 2", "en": "Speed 2", "unit": "1/min"},
    "Q": {"de": "Durchfluss", "en": "Flow rate", "unit": "l/min"},
    "P": {"de": "Leistung", "en": "Power", "unit": "kW"},
    # weitere Spalten bei Bedarf ...
}

# Verzeichnisse anpassen
input_dir = "data/raw"             # Hier liegen deine CSV-Dateien
output_dir = "data/processed"      # Ziel für feather + xlsx
sampling_rate_hz = 50.0            # Messrate in Hz (hier z. B. 50)

# Aufruf der Verarbeitung
all_meta = process_all_files(
    input_dir=input_dir,
    sampling_rate_hz=sampling_rate_hz,
    column_metadata=column_metadata,
    output_dir=output_dir,
    verbose=True
)

# Ausgabe der Ergebnisse
print("\nVerarbeitung abgeschlossen.")
print(f"Insgesamt verarbeitet: {len(all_meta)} Dateien")
print("Beispiel-Metadaten:")
pprint.pprint(all_meta[0] if all_meta else "Keine Daten gefunden.")
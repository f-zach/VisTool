import pandas as pd
import os
import re
import glob

def process_single_file(filepath, sampling_rate_hz, config, output_dir):
    """
    Verarbeitet eine einzelne CSV-Datei:
    - ergänzt Zeitachse
    - extrahiert Metadaten aus Dateinamen basierend auf Konfiguration
    - speichert als .feather und .xlsx

    Args:
        filepath (str): Pfad zur CSV-Datei
        sampling_rate_hz (float): Messrate in Hz
        config (dict): Versuchskonfiguration mit Spalten- und Dateinameninfos
        output_dir (str): Zielverzeichnis für Ausgaben
    """
    # Sicherstellen, dass Zielordner existiert
    feather_dir = os.path.join(output_dir, "feather")
    excel_dir = os.path.join(output_dir, "excel")
    os.makedirs(feather_dir, exist_ok=True)
    os.makedirs(excel_dir, exist_ok=True)

    # Datei einlesen
    df = pd.read_csv(filepath, sep=";", decimal=",", engine="python")
    df.columns = [col.strip().replace("\t", "") for col in df.columns]

    # Zeitachse ergänzen
    dt = 1.0 / sampling_rate_hz
    df.insert(0, "Zeit [s]", [i * dt for i in range(len(df))])

    # Dateiname auswerten
    filename = os.path.basename(filepath)
    name_without_ext = os.path.splitext(filename)[0]
    metadata = {
        "Dateiname": filename,
        "Messrate [Hz]": sampling_rate_hz,
    }

    # Variablen aus Dateinamen extrahieren
    pattern = config.get("filename_pattern")
    var_labels = config.get("variable_labels", {})
    match = re.search(pattern, filename)
    if match:
        for i, var in enumerate(var_labels):
            value = int(match.group(i + 1))
            metadata[f"{var_labels[var]['de']} [{var_labels[var]['unit']}]"] = value

    # Spalten-Metadaten
    column_metadata = config.get("column_metadata", {})

    # Feather speichern
    feather_path = os.path.join(feather_dir, f"{name_without_ext}.feather")
    df.to_feather(feather_path)

    # XLSX speichern mit Metadaten als Header
    excel_path = os.path.join(excel_dir, f"{name_without_ext}.xlsx")
    with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
        workbook  = writer.book
        worksheet = workbook.add_worksheet("Messdaten")
        writer.sheets["Messdaten"] = worksheet

        # Metadaten in die ersten Zeilen schreiben
        row = 0
        worksheet.write(row, 0, "# Metadaten:")
        row += 1
        for key, value in metadata.items():
            worksheet.write(row, 0, key)
            worksheet.write(row, 1, value)
            row += 1
        row += 1  # Leerzeile vor DataFrame

        # DataFrame ab Zeile `row`
        df.to_excel(writer, sheet_name="Messdaten", startrow=row, index=False)

    return feather_path, excel_path, metadata
    return feather_path, excel_path, metadata


def process_all_files(input_dir, sampling_rate_hz, config, output_dir, verbose=True):
    """
    Durchläuft alle CSV-Dateien im Verzeichnis und verarbeitet sie einzeln.

    Args:
        input_dir (str): Verzeichnis mit Rohdaten (.csv)
        sampling_rate_hz (float): Messrate
        config (dict): Versuchskonfiguration mit Spalten- und Dateinameninfos
        output_dir (str): Zielverzeichnis für feather/xlsx
        verbose (bool): Wenn True, Fortschritt ausgeben

    Returns:
        List[dict]: Liste mit Metadaten-Dictionaries aller verarbeiteten Dateien
    """
    csv_files = glob.glob(os.path.join(input_dir, "*.csv"))
    all_metadata = []

    for i, filepath in enumerate(sorted(csv_files)):
        if verbose:
            print(f"[{i+1}/{len(csv_files)}] Verarbeite: {os.path.basename(filepath)}")

        feather_path, excel_path, metadata = process_single_file(
            filepath,
            sampling_rate_hz,
            config,
            output_dir
        )
        metadata["feather_path"] = feather_path
        metadata["excel_path"] = excel_path
        all_metadata.append(metadata)

    return all_metadata
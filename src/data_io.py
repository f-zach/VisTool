import pandas as pd
import os
import re
import json
import glob

def process_single_file(filepath, sampling_rate_hz, config, output_dir):
    """
    Verarbeitet eine einzelne CSV-Datei:
    - ergänzt Zeitachse
    - extrahiert Metadaten aus Dateinamen basierend auf Konfiguration
    - speichert als .feather und .xlsx
    - gibt die extrahierten Metadaten zurück

    Returns:
        Tuple[str, str, dict]: Pfade zu Feather und Excel + Metadaten
    """
    feather_dir = os.path.join(output_dir, "feather")
    excel_dir = os.path.join(output_dir, "excel")
    os.makedirs(feather_dir, exist_ok=True)
    os.makedirs(excel_dir, exist_ok=True)

    df = pd.read_csv(filepath, sep=";", decimal=",", engine="python")
    df.columns = [col.strip().replace("\t", "") for col in df.columns]

    # Zeitachse ergänzen
    dt = 1.0 / sampling_rate_hz
    df.insert(0, "Zeit [s]", [i * dt for i in range(len(df))])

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
            label = var_labels[var]
            metadata[f"{label['de']} [{label['unit']}]"] = value

    # Feather speichern
    feather_path = os.path.join(feather_dir, f"{name_without_ext}.feather")
    df.to_feather(feather_path)

    # Excel speichern mit Metadaten-Header
    excel_path = os.path.join(excel_dir, f"{name_without_ext}.xlsx")
    with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
        worksheet = writer.book.add_worksheet("Messdaten")
        writer.sheets["Messdaten"] = worksheet
        row = 0
        worksheet.write(row, 0, "# Metadaten:")
        row += 1
        for key, value in metadata.items():
            worksheet.write(row, 0, key)
            worksheet.write(row, 1, value)
            row += 1
        row += 1  # Leerzeile
        df.to_excel(writer, sheet_name="Messdaten", startrow=row, index=False)

    return feather_path, excel_path, metadata


def process_all_files(input_dir, sampling_rate_hz, config, output_dir, verbose=True):
    """
    Durchläuft alle CSV-Dateien im Verzeichnis und verarbeitet sie einzeln.
    Speichert dabei eine zentrale JSON-Datei mit allen Metadaten.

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
    all_metadata = {}
    all_meta_list = []

    for i, filepath in enumerate(sorted(csv_files)):
        if verbose:
            print(f"[{i+1}/{len(csv_files)}] Verarbeite: {os.path.basename(filepath)}")

        feather_path, excel_path, metadata = process_single_file(
            filepath,
            sampling_rate_hz,
            config,
            output_dir
        )

        name_without_ext = os.path.splitext(os.path.basename(feather_path))[0]
        all_metadata[name_without_ext] = metadata

        metadata["feather_path"] = feather_path
        metadata["excel_path"] = excel_path
        all_meta_list.append(metadata)

    # zentrale Metadatendatei speichern
    meta_dir = os.path.join(output_dir)
    os.makedirs(meta_dir, exist_ok=True)
    metadata_path = os.path.join(meta_dir, "time_series_metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(all_metadata, f, indent=2)
        
    print("Metadaten gesammelt für:", list(all_metadata.keys()))

    return all_meta_list


def generate_characteristic_data(feather_dir, group_by_param, value_columns, config,
                                  metadata_path="data/processed/time_series/time_series_metadata.json",
                                  output_dir="data/characteristics"):
    """
    Erzeugt gemittelte Kennliniendaten entlang eines wählbaren Parameters (z. B. Schubhebelstellung)
    und speichert sie als Feather- und Excel-Dateien im angegebenen Zielordner.

    Args:
        feather_dir (str): Pfad zum Verzeichnis mit Feather-Dateien (z. B. 'data/time_series')
        group_by_param (str): Name des Parameters, nach dem gruppiert wird (z. B. 'thr')
        value_columns (list[str]): Liste der Spaltennamen, die gemittelt werden sollen
        config (dict): Versuchskonfiguration mit Metadatenstruktur
        metadata_path (str): Pfad zur zentralen JSON-Datei mit den Metadaten
        output_dir (str): Zielordner für die Ausgabe der Kennliniendaten

    Returns:
        pd.DataFrame: Gemittelte Daten gruppiert nach 'group_by_param'
    """
    dfs = []
    os.makedirs(output_dir, exist_ok=True)

    # zentrale Metadaten laden
    if not os.path.exists(metadata_path):
        raise FileNotFoundError(f"Metadatendatei nicht gefunden: {metadata_path}")

    with open(metadata_path, "r", encoding="utf-8") as f:
        all_metadata = json.load(f)

    for file in sorted(os.listdir(feather_dir)):
        if file.endswith(".feather"):
            feather_path = os.path.join(feather_dir, file)
            df = pd.read_feather(feather_path)

            name_without_ext = os.path.splitext(file)[0]
            attrs = all_metadata.get(name_without_ext, {})

            group_val = None
            for var, label in config.get("variable_labels", {}).items():
                meta_key = f"{label['de']} [{label['unit']}]"
                if var == group_by_param and meta_key in attrs:
                    group_val = attrs[meta_key]
                    break

            if group_val is None:
                continue  # falls Datei nicht dazugehörig

            means = df[value_columns].mean().to_dict()
            means[group_by_param] = group_val  # sicherstellen, dass Spalte wie erwartet heißt
            dfs.append(means)

    result_df = pd.DataFrame(dfs)
    if group_by_param not in result_df.columns:
        raise KeyError(f"Spalte '{group_by_param}' nicht im Ergebnis enthalten.")

    result_df = result_df.sort_values(by=group_by_param).reset_index(drop=True)

    # Dateinamen generieren
    filename_base = f"characteristic_by_{group_by_param}"
    feather_path = os.path.join(output_dir, f"{filename_base}.feather")
    excel_path = os.path.join(output_dir, f"{filename_base}.xlsx")

    # Speichern
    result_df.to_feather(feather_path)
    result_df.to_excel(excel_path, index=False)

    return result_df

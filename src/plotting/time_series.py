import pandas as pd
import matplotlib.pyplot as plt
import os

def plot_time_series(feather_file, columns, config, show=True, save_path=None, y_limits=None):
    """
    Erstellt einen Zeitreihenplot aus einer Feather-Datei.

    Args:
        feather_file (str): Pfad zur Feather-Datei
        columns (list[str]): Liste der zu plottenden Spaltennamen
        config (dict): Versuchskonfiguration mit Spaltenmetadaten
        show (bool): Ob der Plot angezeigt werden soll
        save_path (str): Optionaler Pfad zum Speichern des Plots
        y_limits (tuple[float, float] or None): y-Achsen-Grenzen (min, max); wenn None, auto mit min=0
    """
    df = pd.read_feather(feather_file)
    column_meta = config.get("column_metadata", {})

    time_col = "Zeit [s]"
    if time_col not in df.columns:
        raise ValueError(f"'{time_col}' nicht in Datei enthalten")

    # Einheiten prüfen
    units = set()
    for col in columns:
        meta = column_meta.get(col, {})
        unit = meta.get("unit", "")
        units.add(unit)

    if len(units) > 1:
        raise ValueError(f"Die ausgewählten Spalten haben unterschiedliche Einheiten: {units}")

    y_unit = units.pop() if units else ""
    plt.figure(figsize=(10, 5))
    for col in columns:
        if col not in df.columns:
            print(f"Warnung: Spalte '{col}' nicht gefunden.")
            continue

        meta = column_meta.get(col, {})
        label = f"{meta.get('de', col)}"
        unit = meta.get("unit")
        if unit:
            label += f" [{unit}]"

        plt.plot(df[time_col], df[col], label=label)

    plt.xlabel("Zeit [s]")

    # Y-Achsenbeschriftung basierend auf gemeinsamen 'de'-Labels
    labels_de = set()
    for col in columns:
        meta = column_meta.get(col, {})
        labels_de.add(meta.get("de", col))

    if len(labels_de) == 1:
        ylabel = labels_de.pop()
        if y_unit:
            ylabel += f" [{y_unit}]"
    else:
        ylabel = "Messwert"

    plt.ylabel(ylabel)
    plt.title(os.path.basename(feather_file))
    plt.legend()
    plt.grid(True)

    if y_limits:
        plt.ylim(y_limits)
    else:
        ymin, ymax = plt.ylim()
        plt.ylim(bottom=0, top=ymax)

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path)
    if show:
        plt.show()
    plt.close()

import pandas as pd
import matplotlib.pyplot as plt
import os

def plot_characteristic(data_path, x_param, y_columns, config, show=True, save_path=None):
    """
    Plottet eine oder mehrere Kennlinien aus einer Feather- oder Excel-Datei.

    Args:
        data_path (str): Pfad zur Datei mit gemittelten Kennliniendaten (.feather oder .xlsx)
        x_param (str): Name der X-Achsen-Variable (z. B. 'Schubhebelstellung [%]')
        y_columns (list[str]): Liste der Y-Spaltennamen (z. B. ['n1', 'P'])
        config (dict): Versuchskonfiguration mit column_metadata
        show (bool): Ob der Plot angezeigt werden soll
        save_path (str): Optionaler Speicherpfad für den Plot (PNG, PDF)
    """
    # Datei einlesen
    if data_path.endswith(".feather"):
        df = pd.read_feather(data_path)
    elif data_path.endswith(".xlsx"):
        df = pd.read_excel(data_path)
    else:
        raise ValueError("Dateiformat muss .feather oder .xlsx sein")

    if x_param not in df.columns:
        raise KeyError(f"'{x_param}' ist nicht in den Daten enthalten")

    column_meta = config.get("column_metadata", {})

    plt.figure(figsize=(8, 5))
    for col in y_columns:
        if col not in df.columns:
            print(f"Warnung: '{col}' nicht in Daten vorhanden")
            continue

        meta = column_meta.get(col, {})
        label = meta.get("de", col)
        unit = meta.get("unit")
        if unit:
            label += f" [{unit}]"

        plt.plot(df[x_param], df[col], marker="o", label=label)

    plt.xlabel(x_param)
    plt.ylabel("Messwert")
    plt.title("Kennlinie")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path)
    if show:
        plt.show()
    plt.close()

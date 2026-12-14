"""Загрузка и подготовка банковских операций."""
from pathlib import Path

import pandas as pd


def load_transactions_df(file_path: str | Path) -> pd.DataFrame:
    """Загружает Excel-файл в DataFrame без выполнения действий при импорте."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Файл не найден: {path}")
    df = pd.read_excel(path)
    return df.where(pd.notna(df), None)


def normalize_transactions_df(data: pd.DataFrame) -> pd.DataFrame:
    """Приводит выгрузку операций к колонкам, используемым веб-страницами.

    Поддерживает исходную учебную схему (date/state/amount/description) и
    русскоязычную банковскую выгрузку (Дата операции/Статус/Сумма платежа).
    Исходные суммы не меняются: знак суммы должен определяться источником данных.
    """
    df = data.copy()
    aliases = {
        "Дата операции": "date",
        "Статус": "state",
        "Сумма платежа": "amount",
        "Описание": "description",
        "Категория": "category",
        "Номер карты": "card",
    }
    for target, source in aliases.items():
        if target not in df.columns and source in df.columns:
            df[target] = df[source]

    if "Дата операции" in df.columns:
        df["Дата операции"] = pd.to_datetime(df["Дата операции"], errors="coerce", utc=True).dt.tz_localize(None)
    if "Статус" not in df.columns:
        df["Статус"] = "OK"
    else:
        df["Статус"] = df["Статус"].replace({"EXECUTED": "OK"})
    if "Сумма платежа" in df.columns:
        df["Сумма платежа"] = pd.to_numeric(df["Сумма платежа"], errors="coerce").fillna(0)
    if "Описание" not in df.columns:
        df["Описание"] = ""
    if "Категория" not in df.columns:
        # В учебном наборе отдельной категории нет — используем описание как тип операции.
        df["Категория"] = df["Описание"].fillna("Без категории")
    if "Номер карты" not in df.columns and "from" in df.columns:
        df["Номер карты"] = df["from"]
    return df

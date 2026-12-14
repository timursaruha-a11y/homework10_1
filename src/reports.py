"""Формирование аналитических отчётов."""
from pathlib import Path

import pandas as pd


def _transactions_frame(transactions: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(transactions)
    if df.empty:
        return df
    if "Категория" not in df and "category" in df:
        df["Категория"] = df["category"]
    if "Категория" not in df and "description" in df:
        df["Категория"] = df["description"]
    amount_column = next((name for name in ("Сумма платежа", "Сумма операции", "amount") if name in df), None)
    if amount_column is None:
        raise ValueError("В данных отсутствует столбец с суммой")
    df["_amount"] = pd.to_numeric(df[amount_column], errors="coerce").fillna(0)
    return df


def spending_by_category(transactions: list[dict], category: str | None = None) -> pd.DataFrame:
    """Формирует сводную таблицу расходов по категориям.

    Для банковских выгрузок с отрицательными суммами учитываются только расходы.
    Для учебной схемы с полем amount (сумма без знака) агрегируются суммы операций;
    такой файл сам по себе не позволяет отличить поступления от расходов.
    """
    columns = ["Категория", "Сумма расходов"]
    df = _transactions_frame(transactions)
    if df.empty:
        return pd.DataFrame(columns=columns)
    if "Категория" not in df:
        raise ValueError("В данных отсутствует столбец категории или описания")
    source_amount = next(name for name in ("Сумма платежа", "Сумма операции", "amount") if name in df)
    if source_amount == "amount":
        df = df[df["_amount"] > 0].copy()
    else:
        df = df[df["_amount"] < 0].copy()
    df["Сумма расходов"] = df["_amount"].abs()
    if category:
        df = df[df["Категория"].astype(str).str.casefold() == category.casefold()]
    report = df.groupby("Категория", dropna=False)["Сумма расходов"].sum().reset_index()
    report["Сумма расходов"] = report["Сумма расходов"].round(2)
    return report.sort_values("Сумма расходов", ascending=False).reset_index(drop=True)


def spending_by_weekday(transactions: list[dict]) -> pd.DataFrame:
    """Суммирует расходы по дням недели (понедельник—воскресенье)."""
    df = _transactions_frame(transactions)
    columns = ["День недели", "Сумма расходов"]
    if df.empty:
        return pd.DataFrame(columns=columns)
    date_column = "Дата операции" if "Дата операции" in df else "date"
    if date_column not in df:
        raise ValueError("В данных отсутствует дата операции")
    source_amount = next(name for name in ("Сумма платежа", "Сумма операции", "amount") if name in df)
    df["_date"] = pd.to_datetime(df[date_column], errors="coerce", dayfirst=True)
    df = df.dropna(subset=["_date"])
    df = df[df["_amount"] < 0] if source_amount != "amount" else df[df["_amount"] > 0]
    df["День недели"] = df["_date"].dt.day_name()
    df["Сумма расходов"] = df["_amount"].abs()
    return df.groupby("День недели")["Сумма расходов"].sum().reindex(
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], fill_value=0
    ).rename_axis("День недели").reset_index()


def spending_by_workday(transactions: list[dict]) -> pd.DataFrame:
    """Разделяет расходы на рабочие и выходные дни."""
    df = _transactions_frame(transactions)
    columns = ["Тип дня", "Сумма расходов"]
    if df.empty:
        return pd.DataFrame(columns=columns)
    date_column = "Дата операции" if "Дата операции" in df else "date"
    if date_column not in df:
        raise ValueError("В данных отсутствует дата операции")
    source_amount = next(name for name in ("Сумма платежа", "Сумма операции", "amount") if name in df)
    df["_date"] = pd.to_datetime(df[date_column], errors="coerce", dayfirst=True)
    df = df.dropna(subset=["_date"])
    df = df[df["_amount"] < 0] if source_amount != "amount" else df[df["_amount"] > 0]
    df["Тип дня"] = df["_date"].dt.dayofweek.map(lambda day: "Выходной" if day >= 5 else "Рабочий")
    df["Сумма расходов"] = df["_amount"].abs()
    return df.groupby("Тип дня")["Сумма расходов"].sum().reindex(["Рабочий", "Выходной"], fill_value=0).rename_axis("Тип дня").reset_index()


def save_report_to_excel(report: pd.DataFrame, file_path: str = "reports/spending_by_category.xlsx") -> None:
    """Сохраняет DataFrame в Excel, автоматически создавая папку."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    report.to_excel(path, index=False)

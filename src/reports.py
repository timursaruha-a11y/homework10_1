
import pandas as pd
from pathlib import Path


def spending_by_category(
    transactions: list[dict],
    category: str | None = None,
) -> pd.DataFrame:
    """
    Формирует отчёт о расходах по категориям.

    Если указана категория, возвращает расходы
    только по ней.
    """

    df = pd.DataFrame(transactions)

    if df.empty:
        return pd.DataFrame(
            columns=["Категория", "Сумма расходов"]
        )

    if "Категория" not in df.columns:
        raise ValueError("В данных отсутствует столбец 'Категория'")

    # Используем столбец суммы из Excel.
    amount_column = (
        "Сумма платежа"
        if "Сумма платежа" in df.columns
        else "Сумма операции"
    )

    if amount_column not in df.columns:
        raise ValueError("В данных отсутствует столбец с суммой")

    df[amount_column] = pd.to_numeric(
        df[amount_column],
        errors="coerce"
    )

    # Отбираем только расходы.
    df = df[df[amount_column] < 0].copy()

    # Переводим отрицательные расходы в положительные.
    df["Сумма расходов"] = df[amount_column].abs()

    if category:
        df = df[
            df["Категория"].str.lower() == category.lower()
        ]

    # Группируем расходы по категориям.
    report = (
        df.groupby("Категория")["Сумма расходов"]
        .sum()
        .reset_index()
    )

    report["Сумма расходов"] = report[
        "Сумма расходов"
    ].round(2)

    return report.sort_values(
        by="Сумма расходов",
        ascending=False
    )


def save_report_to_excel(
    report: pd.DataFrame,
    file_path: str = "reports/spending_by_category.xlsx",
) -> None:
    """Сохраняет отчёт в Excel."""

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    report.to_excel(path, index=False)

from pathlib import Path
import pandas as pd


def load_transactions_df(file_path: str) -> pd.DataFrame:
    """Загружает банковские операции из Excel напрямую в DataFrame."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Файл не найден: {path}")

    df = pd.read_excel(path)
    # Заменяем NaN на None (или оставляем как есть, если main_page умеет работать с NaN)
    return df.where(pd.notna(df), None)


# Прямая загрузка в DataFrame без лишней конвертации
df_operations = load_transactions_df("data/operations.xls")

# Вызов вашей основной функции
result = main_page("2026-12-14 10:00:00", df_operations)

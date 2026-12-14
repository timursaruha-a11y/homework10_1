"""Формирование JSON-данных для веб-страниц."""
import json
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

from src.data_loader import normalize_transactions_df

logger = logging.getLogger(__name__)


def get_greeting(dt: datetime) -> str:
    if 6 <= dt.hour < 12:
        return "Доброе утро"
    if 12 <= dt.hour < 18:
        return "Добрый день"
    if 18 <= dt.hour < 23:
        return "Добрый вечер"
    return "Доброй ночи"


def load_user_settings() -> dict:
    path = Path("user_settings.json")
    try:
        with path.open(encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        logger.warning("Настройки не найдены или содержат некорректный JSON")
        return {"user_currencies": [], "user_stocks": []}


def get_currency_rates(currencies: list) -> list:
    """Получает курсы валют; при ошибке возвращает пустой список, не подставляя фиктивные цены."""
    if not currencies:
        return []
    try:
        response = requests.get("https://open.er-api.com/v6/latest/RUB", timeout=5)
        response.raise_for_status()
        rates = response.json().get("rates", {})
        return [
            {"currency": code, "rate": round(1 / rates[code], 4)}
            for code in currencies if rates.get(code)
        ]
    except (requests.RequestException, ValueError, TypeError, ZeroDivisionError) as error:
        logger.warning("Не удалось получить курсы валют: %s", error)
        return []


def get_stock_prices(stocks: list) -> list:
    """Возвращает пустой список, пока источник котировок акций не настроен."""
    if stocks:
        logger.info("Источник котировок акций не настроен")
    return []


def _prepare(data: pd.DataFrame) -> pd.DataFrame:
    return normalize_transactions_df(data)


def main_page(date_str: str, df_operations: pd.DataFrame) -> str:
    """Генерирует JSON для главной страницы на основе операций с начала месяца."""
    dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    df = _prepare(df_operations)
    if "Дата операции" not in df.columns or "Сумма платежа" not in df.columns:
        raise ValueError("В данных должны присутствовать дата и сумма операции")
    start = dt.replace(day=1, hour=0, minute=0, second=0)
    filtered = df[(df["Дата операции"] >= start) & (df["Дата операции"] <= dt) & (df["Статус"] == "OK")].copy()

    cards = []
    if "Номер карты" in filtered.columns:
        expenses = filtered[filtered["Сумма платежа"] < 0]
        for card, total in expenses.groupby("Номер карты")["Сумма платежа"].sum().abs().items():
            if pd.notna(card) and str(card).strip():
                cards.append({"last_digits": str(card).replace("*", "")[-4:], "total_spent": round(float(total), 2), "cashback": round(float(total) * 0.01, 2)})
    if not cards:
        cards = [{"last_digits": "0000", "total_spent": 0.0, "cashback": 0.0}]

    top = filtered.assign(_abs=filtered["Сумма платежа"].abs()).nlargest(5, "_abs")
    top_transactions = []
    for _, row in top.iterrows():
        date_value = row["Дата операции"]
        top_transactions.append({
            "date": date_value.strftime("%d.%m.%Y"),
            "amount": round(float(row["Сумма платежа"]), 2),
            "category": str(row.get("Категория", "Без категории")),
            "description": str(row.get("Описание", "")),
        })

    settings = load_user_settings()
    response = {
        "greeting": get_greeting(dt),
        "cards": cards,
        "top_transactions": top_transactions,
        "currency_rates": get_currency_rates(settings.get("user_currencies", [])),
        "stock_prices": get_stock_prices(settings.get("user_stocks", [])),
    }
    return json.dumps(response, ensure_ascii=False, indent=4)


def events_page(date_str: str, df_operations: pd.DataFrame, range_type: str = "M") -> str:
    """Генерирует JSON с расходами и поступлениями за выбранный период."""
    dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    df = _prepare(df_operations)
    if df.empty:
        filtered = df.copy()
        start = dt
    else:
        if range_type == "W":
            start = dt - pd.Timedelta(days=7)
        elif range_type == "Y":
            start = dt.replace(month=1, day=1, hour=0, minute=0, second=0)
        elif range_type == "ALL":
            start = df["Дата операции"].min()
        else:
            start = dt.replace(day=1, hour=0, minute=0, second=0)
        filtered = df[(df["Дата операции"] >= start) & (df["Дата операции"] <= dt) & (df["Статус"] == "OK")].copy()

    amount = filtered["Сумма платежа"] if "Сумма платежа" in filtered else pd.Series(dtype=float)
    category = filtered["Категория"] if "Категория" in filtered else pd.Series(dtype=str)
    expenses = filtered[amount < 0].copy()
    income = filtered[amount > 0].copy()
    if not expenses.empty:
        expenses["Сумма платежа"] = expenses["Сумма платежа"].abs()
    transfer_categories = ["Наличные", "Переводы"]
    transfer_rows = expenses[expenses["Категория"].isin(transfer_categories)]
    main_rows = expenses[~expenses["Категория"].isin(transfer_categories)]

    def grouped(frame: pd.DataFrame) -> list:
        if frame.empty:
            return []
        values = frame.groupby("Категория")["Сумма платежа"].sum().sort_values(ascending=False)
        return [{"category": str(name), "amount": int(round(value))} for name, value in values.items()]

    main_groups = grouped(main_rows)
    if len(main_groups) > 7:
        rest = sum(item["amount"] for item in main_groups[7:])
        main_groups = main_groups[:7] + ([{"category": "Остальное", "amount": rest}] if rest else [])
    settings = load_user_settings()
    result = {
        "expenses": {"total_amount": int(round(expenses["Сумма платежа"].sum())) if not expenses.empty else 0,
                     "main": main_groups, "transfers_and_cash": grouped(transfer_rows)},
        "income": {"total_amount": int(round(income["Сумма платежа"].sum())) if not income.empty else 0,
                   "main": grouped(income)},
        "currency_rates": get_currency_rates(settings.get("user_currencies", [])),
        "stock_prices": get_stock_prices(settings.get("user_stocks", [])),
    }
    return json.dumps(result, ensure_ascii=False, indent=4)

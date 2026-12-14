"""Сервисы для анализа банковских операций."""
import json
import re
from typing import Any

import pandas as pd


def _value(transaction: dict, *keys: str, default: Any = "") -> Any:
    for key in keys:
        if key in transaction and transaction[key] not in (None, ""):
            return transaction[key]
    return default


def cash_back_categories(data: list[dict], year: int, month: int) -> str:
    """Суммирует начисленный кешбэк по категориям за месяц."""
    result: dict[str, float] = {}
    for tx in data:
        raw_date = _value(tx, "Дата операции", "date")
        if not raw_date:
            continue
        date = pd.to_datetime(raw_date, errors="coerce", dayfirst=True)
        if pd.isna(date) or date.year != year or date.month != month:
            continue
        category = str(_value(tx, "Категория", "category", default="Без категории"))
        cashback = _value(tx, "Кэшбэк", "Бонусы (включая кэшбэк)", "Кешбэк", "cashback", default=0)
        try:
            value = float(cashback)
        except (TypeError, ValueError):
            value = 0.0
        if value > 0:
            result[category] = result.get(category, 0.0) + value
    return json.dumps({key: round(value, 2) for key, value in result.items()}, ensure_ascii=False, indent=4)


def investment_bank(month: str, transactions: list[dict], limit: int) -> float:
    """Рассчитывает условные накопления от округления расходов до limit."""
    if limit <= 0:
        raise ValueError("Лимит округления должен быть положительным")
    total = 0.0
    for tx in transactions:
        raw_date = _value(tx, "Дата операции", "date")
        date = pd.to_datetime(raw_date, errors="coerce", dayfirst=True)
        if pd.isna(date) or date.strftime("%Y-%m") != month:
            continue
        raw_amount = _value(tx, "Сумма операции", "Сумма платежа", "amount", default=0)
        try:
            amount = abs(float(raw_amount))
        except (TypeError, ValueError):
            continue
        if amount:
            total += (limit - amount % limit) % limit
    return round(total, 2)


def simple_search(query: str, transactions: list[dict]) -> str:
    """Ищет операции по описанию или категории без учёта регистра."""
    if not query.strip():
        return json.dumps([], ensure_ascii=False)
    needle = query.casefold()
    results = [tx for tx in transactions if needle in str(_value(tx, "Описание", "description")).casefold()
               or needle in str(_value(tx, "Категория", "category")).casefold()]
    return json.dumps(results, ensure_ascii=False, indent=4, default=str)


def phone_number_search(transactions: list[dict]) -> str:
    """Находит операции, в описании которых есть российский номер телефона."""
    pattern = re.compile(r"(?:\+7|8)\s?\(?\d{3}\)?\s?\d{3}[-\s]?\d{2}[-\s]?\d{2}")
    result = [tx for tx in transactions if pattern.search(str(_value(tx, "Описание", "description")))]
    return json.dumps(result, ensure_ascii=False, indent=4, default=str)


def person_transfers_search(transactions: list[dict]) -> str:
    """Находит переводы физическим лицам по описанию операции."""
    pattern = re.compile(r"перевод(?:\s+физическому лицу|\s+частному лицу|\s+клиенту)?", re.IGNORECASE)
    result = [tx for tx in transactions if pattern.search(str(_value(tx, "Описание", "description")))]
    return json.dumps(result, ensure_ascii=False, indent=4, default=str)

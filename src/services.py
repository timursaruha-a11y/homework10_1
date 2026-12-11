import json
import re
from typing import Any, Dict, List
import pandas as pd


def cash_back_categories(data: List[Dict[str, Any]], year: int, month: int) -> str:
    """
    Анализирует, сколько на каждой категории можно было заработать кешбэка в указанном месяце.
    Возвращает JSON-строку.
    """
    analysis = {}
    for tx in data:
        # Проверяем дату транзакции
        date_str = tx.get("Дата операции")
        if not date_str:
            continue
        # Поддерживаем форматы YYYY-MM-DD и DD.MM.YYYY
        if "." in date_str:
            dt = pd.to_datetime(date_str, format="%d.%m.%Y")
        else:
            dt = pd.to_datetime(date_str)

        if dt.year == year and dt.month == month:
            category = tx.get("Категория", "Разное")
            # Извлекаем кэшбэк или бонусы
            cb = tx.get("Кэшбэк") or tx.get("Бонусы (включая кэшбэк)") or tx.get("Кешбэк") or 0
            try:
                cb_val = float(cb)
            except ValueError:
                cb_val = 0.0

            if cb_val > 0:
                analysis[category] = analysis.get(category, 0.0) + cb_val

    # Округляем значения для красоты
    analysis = {k: round(v, 2) for k, v in analysis.items()}
    return json.dumps(analysis, ensure_ascii=False, indent=4)


def investment_bank(month: str, transactions: List[Dict[str, Any]], limit: int) -> float:
    """
    Рассчитывает сумму, которую удалось бы отложить в Инвесткопилку за указанный месяц ('YYYY-MM').
    """
    total_saved = 0.0
    for tx in transactions:
        date_str = tx.get("Дата операции")  # 'YYYY-MM-DD'
        if not date_str or not date_str.startswith(month):
            continue

        # Сумма операции (должна быть положительным числом траты для округления)
        amount = tx.get("Сумма операции", 0)
        try:
            amount = float(amount)
        except ValueError:
            continue

        if amount <= 0:
            continue

        # Логика округления вверх до ближайшего кратного числу limit
        if amount % limit == 0:
            continue

        rounded_amount = ((amount // limit) + 1) * limit
        savings = rounded_amount - amount
        total_saved += savings

    return round(total_saved, 2)


def simple_search(query: str, transactions: List[Dict[str, Any]]) -> str:
    """
    Поиск транзакций по подстроке в Описании или Категории (регистронезависимый).
    """
    if not query:
        return json.dumps([], ensure_ascii=False)

    query_lower = query.lower()
    results = []

    for tx in transactions:
        category = str(tx.get("Категория", "")).lower()
        description = str(tx.get("Описание", "")).lower()

        if query_lower in category or query_lower in description:
            results.append(tx)

    return json.dumps(results, ensure_ascii=False, indent=4)


def phone_number_search(transactions: List[Dict[str, Any]]) -> str:
    """
    Ищет все транзакции, содержащие мобильные телефонные номера в описании.
    Поддерживает форматы +7 (900) 000-00-00, 89000000000 и т.д.
    """
    # Регулярное выражение для поиска российских мобильных номеров
    phone_pattern = re.compile(r'(?:\+7|8)\s?\(?\d{3}\)?\s?\d{3}[-\s]?\d{2}[-\s]?\d{2}')
    results = []

    for tx in transactions:
        description = str(tx.get("Описание", ""))
        if phone_pattern.search(description):
            results.append(tx)

    return json.dumps(results, ensure_ascii=False, indent=4)

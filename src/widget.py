import re
from collections import Counter

from src.masks import get_mask_account, get_mask_card_number


def process_bank_search(data: list[dict], search: str) -> list[dict]:
    """Фильтрует список операций по наличию строки поиска в описании (без учета регистра)."""
    if not search:
        return data
    pattern = re.compile(re.escape(search), re.IGNORECASE)
    result = []
    for transaction in data:
        description = transaction.get("description")
        if isinstance(description, str) and pattern.search(description):
            result.append(transaction)
    return result


def process_bank_operations(data: list[dict], categories: list[str]) -> dict[str, int]:
    """Подсчитывает количество операций для каждой переданной категории из поля description."""
    matched_categories = []
    for transaction in data:
        description = transaction.get("description")
        if not isinstance(description, str):
            continue
        for category in categories:
            if re.search(re.escape(category), description, re.IGNORECASE):
                matched_categories.append(category)
    counts = Counter(matched_categories)
    return {category: counts[category] for category in categories}


def mask_account_card(type_and_number: str) -> str:
    """Функция принимает тип и номер карты или счета и возвращает замаскированный номер"""
    parts = type_and_number.rsplit(" ", 1)
    if len(parts) != 2:
        return type_and_number
    name, number = parts
    if "Счет" in name:
        return f"{name} {get_mask_account(number)}"
    return f"{name} {get_mask_card_number(number)}"


def get_date(string_whith_data: str) -> str:
    """Изменяет формат даты."""
    return ".".join(string_whith_data.split("T")[0].split("-")[::-1])

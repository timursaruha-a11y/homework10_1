"""Конвертация валюты через API apilayer."""
import os

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_KEY")
BASE_URL = "https://api.apilayer.com/exchangerates_data/convert"


def convert_to_rub(transaction: dict) -> float:
    """Возвращает сумму операции в рублях; при недоступности API — 0.0."""
    operation = transaction.get("operationAmount", {})
    try:
        amount = float(operation.get("amount", 0) or 0)
    except (TypeError, ValueError):
        return 0.0
    currency = operation.get("currency", {}).get("code", "RUB")
    if currency == "RUB":
        return amount
    if currency not in {"USD", "EUR"}:
        return 0.0

    headers = {"apikey": API_KEY} if API_KEY else {}
    params = {"from": currency, "to": "RUB", "amount": amount}
    try:
        response = requests.get(BASE_URL, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        return float(response.json().get("result", 0.0))
    except (requests.RequestException, TypeError, ValueError, KeyError):
        return 0.0

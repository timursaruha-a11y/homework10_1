import json

import pandas as pd

from src.data_loader import normalize_transactions_df
from src.reports import spending_by_category, spending_by_weekday, spending_by_workday
from src.services import simple_search
from src.views import events_page, main_page


def test_normalize_demo_schema():
    frame = pd.DataFrame([{"date": "2023-09-05T11:30:32Z", "state": "EXECUTED",
                           "amount": 125, "description": "Покупка", "from": "Card 1234"}])
    result = normalize_transactions_df(frame)
    assert result.loc[0, "Статус"] == "OK"
    assert result.loc[0, "Сумма платежа"] == 125
    assert result.loc[0, "Категория"] == "Покупка"


def test_simple_search_supports_demo_schema():
    result = json.loads(simple_search("покупка", [{"description": "Покупка продуктов"}]))
    assert len(result) == 1


def test_views_accept_demo_schema():
    frame = pd.DataFrame([{"date": "2023-09-05T11:30:32Z", "state": "EXECUTED",
                           "amount": 125, "description": "Перевод", "currency_code": "RUB"}])
    main = json.loads(main_page("2023-09-30 23:59:59", frame))
    events = json.loads(events_page("2023-09-30 23:59:59", frame))
    assert main["greeting"] == "Доброй ночи"
    assert len(main["top_transactions"]) == 1
    assert events["income"]["total_amount"] == 125


def test_spending_reports_accept_signed_bank_export():
    rows = [
        {"Дата операции": "2024-01-08", "Категория": "Еда", "Сумма платежа": -100},
        {"Дата операции": "2024-01-07", "Категория": "Еда", "Сумма платежа": -50},
    ]
    assert spending_by_category(rows).iloc[0]["Сумма расходов"] == 150
    assert spending_by_weekday(rows)["Сумма расходов"].sum() == 150
    assert spending_by_workday(rows)["Сумма расходов"].sum() == 150


from src.reports import spending_by_category


def test_spending_by_category():
    transactions = [
        {
            "Категория": "Супермаркеты",
            "Сумма платежа": -1000
        },
        {
            "Категория": "Супермаркеты",
            "Сумма платежа": -500
        },
        {
            "Категория": "Рестораны",
            "Сумма платежа": -700
        },
        {
            "Категория": "Супермаркеты",
            "Сумма платежа": 2000
        },
    ]

    result = spending_by_category(transactions)

    assert len(result) == 2

    supermarket = result[
        result["Категория"] == "Супермаркеты"
    ]

    assert supermarket.iloc[0]["Сумма расходов"] == 1500


def test_spending_by_category_filter():
    transactions = [
        {
            "Категория": "Супермаркеты",
            "Сумма платежа": -1000
        },
        {
            "Категория": "Рестораны",
            "Сумма платежа": -500
        },
    ]

    result = spending_by_category(
        transactions,
        "Супермаркеты"
    )

    assert len(result) == 1
    assert result.iloc[0]["Сумма расходов"] == 1000


def test_empty_transactions():
    result = spending_by_category([])

    assert result.empty

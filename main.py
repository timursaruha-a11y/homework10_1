import os
from data import read_csv_transactions, read_excel_transactions  # укажите ваши имена функций чтения CSV/XLSX
from src.generators import filter_by_currency
from src.processing import filter_by_state, sort_by_date
from src.processing import process_bank_search
from src.utils import get_transactions
from src.widget import get_date, mask_account_card


def format_transaction(transaction: dict) -> str:
    """Форматирует одну транзакцию для вывода в консоль по ТЗ."""
    date_str = get_date(str(transaction.get("date", "")))
    description = transaction.get("description", "")

    from_raw = transaction.get("from")
    to_raw = transaction.get("to")

    # В CSV/XLSX пустые ячейки из pandas могут приходить как float('nan')
    from_str = mask_account_card(str(from_raw)) if isinstance(from_raw, str) and from_raw else ""
    to_str = mask_account_card(str(to_raw)) if isinstance(to_raw, str) and to_raw else ""

    if from_str and to_str:
        route = f"{from_str} -> {to_str}"
    else:
        route = to_str or from_str

    # Извлекаем сумму и валюту в зависимости от формата (JSON или CSV/XLSX)
    op_amount = transaction.get("operationAmount")
    if isinstance(op_amount, dict):
        amount = op_amount.get("amount", "")
        currency = op_amount.get("currency", {}).get("name", "")
    else:
        amount = transaction.get("amount", "")
        currency_code = transaction.get("currency_code", "")
        currency = "руб." if currency_code == "RUB" else currency_code

    return f"{date_str} {description}\n{route}\nСумма: {amount} {currency}"


def main() -> None:
    """Главная функция запуска консольного интерфейса."""
    print("Привет! Добро пожаловать в программу работы с банковскими транзакциями.")
    print("Выберите необходимый пункт меню:")
    print("1. Получить информацию о транзакциях из JSON-файла")
    print("2. Получить информацию о транзакциях из CSV-файла")
    print("3. Получить информацию о транзакциях из XLSX-файла")

    while True:
        choice = input().strip()
        if choice == "1":
            print("Для обработки выбран JSON-файл.")
            transactions = get_transactions(os.path.join("data", "operations.json"))
            break
        elif choice == "2":
            print("Для обработки выбран CSV-файл.")
            transactions = read_csv_transactions(os.path.join("data", "transactions.csv"))
            break
        elif choice == "3":
            print("Для обработки выбран XLSX-файл.")
            transactions = read_excel_transactions(os.path.join("data", "transactions_excel.xlsx"))
            break
        else:
            print("Некорректный выбор. Введите 1, 2 или 3:")

    available_statuses = ["EXECUTED", "CANCELED", "PENDING"]
    while True:
        print("\nВведите статус, по которому необходимо выполнить фильтрацию.")
        print("Доступные для фильтровки статусы: EXECUTED, CANCELED, PENDING")
        status_input = input().strip()
        status_upper = status_input.upper()

        if status_upper in available_statuses:
            print(f'Операции отфильтрованы по статусу "{status_upper}"')
            transactions = filter_by_state(transactions, status_upper)
            break
        else:
            print(f'Статус операции "{status_input}" недоступен.')

    print("\nОтсортировать операции по дате? Да/Нет")
    if input().strip().lower() == "да":
        print("Отсортировать по возрастанию или по убыванию?")
        order = input().strip().lower()
        is_reverse = order == "по убыванию"
        transactions = sort_by_date(transactions, reverse=is_reverse)

    print("\nВыводить только рублевые транзакции? Да/Нет")
    if input().strip().lower() == "да":
        transactions = list(filter_by_currency(transactions, "RUB"))

    print("\nОтфильтровать список транзакций по определенному слову в описании? Да/Нет")
    if input().strip().lower() == "да":
        print("Введите слово для поиска:")
        search_word = input().strip()
        transactions = process_bank_search(transactions, search_word)

    print("\nРаспечатываю итоговый список транзакций...")
    if not transactions:
        print("Не найдено ни одной транзакции, подходящей под ваши условия фильтрации.")
    else:
        print(f"\nВсего банковских операций в выборке: {len(transactions)}\n")
        for item in transactions:
            print(format_transaction(item))
            print()


if __name__ == "__main__":
    main()

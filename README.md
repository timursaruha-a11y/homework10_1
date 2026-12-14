# Анализ банковских транзакций

Учебное Python-приложение для чтения банковских операций из JSON, CSV и Excel,
фильтрации и поиска транзакций, формирования JSON для веб-страниц и Excel-отчётов.

## Реализованные категории курсовой

### Веб-страницы (`src/views.py`)
- `main_page(date_str, df_operations)` — приветствие, операции за месяц, расходы по картам,
  топ-5 операций, курсы валют и котировки (если источник настроен).
- `events_page(date_str, df_operations, range_type="M")` — расходы и поступления за период.

### Сервисы (`src/services.py`)
- `simple_search(query, transactions)` — поиск по описанию и категории.
- `cash_back_categories(data, year, month)` — группировка начисленного кешбэка.
- `investment_bank(month, transactions, limit)` — расчёт округления расходов.
- `phone_number_search(transactions)` — поиск телефонных номеров в описании.
- `person_transfers_search(transactions)` — поиск операций с описанием перевода.

### Отчёты (`src/reports.py`)
- `spending_by_category(transactions, category=None)` — расходы по категориям.
- `spending_by_weekday(transactions)` — расходы по дням недели.
- `spending_by_workday(transactions)` — расходы в рабочие и выходные дни.
- `save_report_to_excel(report, file_path)` — сохранение отчёта в XLSX.

Дополнительно сохранены учебные модули маскирования, декораторов, генераторов и обработки.

## Установка

Требуется Python 3.11 или новее.

### Через pip

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

### Через Poetry

```bash
poetry install
```

## Данные

В каталоге `data/` лежат демонстрационные файлы:
- `operations.json`;
- `transactions.csv`;
- `transactions_excel.xlsx`.

Для запуска консольного приложения используется меню выбора источника:

```bash
python main.py
```

При запуске из корня проекта выберите `1` (JSON), `2` (CSV) или `3` (Excel).

## Использование веб-страниц и отчётов

```python
import json
import pandas as pd
from src.views import main_page, events_page
from src.reports import spending_by_category, save_report_to_excel

operations = pd.read_excel("data/transactions_excel.xlsx")
print(json.loads(main_page("2023-09-30 23:59:59", operations)))
print(json.loads(events_page("2023-09-30 23:59:59", operations, "M")))

report = spending_by_category(operations.to_dict(orient="records"))
save_report_to_excel(report)
```

`normalize_transactions_df` поддерживает как англоязычные поля демонстрационного набора
(`date`, `state`, `amount`, `description`), так и русскоязычные поля банковской выгрузки
(`Дата операции`, `Статус`, `Сумма платежа`, `Категория`, `Описание`). Исходные суммы
не меняются. Если файл содержит только неотрицательное поле `amount` без категории,
отличить поступления от расходов и восстановить настоящую категорию невозможно;
в этом случае отчёт использует описание как тип операции. Для точного отчёта о расходах
используйте банковскую выгрузку с отдельной категорией и знаковыми суммами.

Курсы валют загружаются из внешнего источника. Если сеть недоступна, список будет пустым.
Для конвертации из USD/EUR в RUB через apilayer укажите `API_KEY` в `.env`.
Фиктивные курсы и котировки не подставляются.

## Тестирование

```bash
pytest -q
```

## Структура

```text
src/       бизнес-логика и обработка данных
data/      демонстрационные данные
reports/   создаваемые Excel-отчёты
logs/      журналы работы модулей
test/      автоматические тесты
main.py    консольный запуск
```

# Finance Tracker

Курсовой проект по дисциплине «Технология программирования». Finance Tracker — настольное приложение на Python и Tkinter для учёта личных доходов и расходов в тенге.

## Возможности

- Добавление, редактирование и удаление операций с датой, суммой, категорией и комментарием.
- Поиск по категории и комментарию, фильтрация по типу операции и периоду.
- Просмотр записей за всё время, текущую неделю, месяц или выбранный диапазон.
- Подсчёт доходов и расходов по видимым строкам. Общий баланс считается по всему журналу.
- Локальное хранение в JSON, светлая и тёмная темы.

## Запуск

Рекомендуется Python 3.11 с Tkinter. Команды выполняются из корня репозитория. Для работы приложения достаточно стандартной библиотеки Python.

```powershell
git clone https://github.com/Poizonn0/finance-tracker.git
cd finance-tracker
python -m finance_tracker.main
```

Приложение создаст локальный `expenses.json` при первом запуске. Для демонстрации можно скопировать [пример журнала](examples/expenses.sample.json), чтобы правки сохранялись в отдельном файле.

```powershell
Copy-Item examples/expenses.sample.json demo.local.json
python -m finance_tracker.main --data demo.local.json
```

В VS Code также можно открыть `finance_tracker/main.py` и нажать **Run Python File**.

## Тестирование

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -v tests
```

Полный набор содержит 134 случая. Короткий набор из 10 проверок запускается отдельно.

```powershell
python -m pytest -v tests/finance_tracker_quick.py
```

Для короткого набора можно запустить `tests/finance_tracker_quick.py` кнопкой **Run Python File** в VS Code или открыть `run_quick_tests.cmd` на Windows. Проверки используют временные журналы. Для сценариев с Tkinter требуется графическая среда. GitHub Actions запускает оба набора при отправке изменений и открытии pull request.

## Структура

| Путь | Назначение |
| --- | --- |
| `finance_tracker/main.py` | Точка входа и выбор файла данных |
| `finance_tracker/app.py`, `view.py` | Контроллер и интерфейс Tkinter |
| `finance_tracker/transactions.py`, `storage.py` | Обработка операций и хранение JSON |
| `finance_tracker/widgets/` | Виджеты интерфейса |
| `tests/` | Полный и короткий наборы pytest |
| `examples/` | Вымышленные операции для демонстрации |
| `docs/` | Пояснительная записка и бланки |

## Документы

- [Пояснительная записка с листом задания](docs/report.docx)
- [Титульный лист](docs/title-page.pdf)
- [Лист задания](docs/assignment.pdf)
- [Бланк справки о проверке оригинальности](docs/originality-form.pdf)

# Цена ночи в Лондоне

Модель прогнозирует цену ночи в Лондоне по объявлениям Inside Airbnb. Каждая строка CSV описывает одно объявление. Целевая переменная `price` — цена в фунтах за ночь. Учебный файл хранится в `s3://mlops26-course-bucket/prepared/train.csv`.

## Настройка S3

Скопируйте `.env.example` в `.env` в корне проекта. В Windows PowerShell используйте `Copy-Item .env.example .env`, в Linux или macOS — `cp .env.example .env`. Впишите учебный ID ключа в `AWS_ACCESS_KEY_ID` и секрет в `AWS_SECRET_ACCESS_KEY`. Имена региона (`AWS_DEFAULT_REGION`), S3-адреса (`S3_ENDPOINT_URL`), бакета (`S3_BUCKET`) и объекта (`S3_KEY`) уже заданы в образце. Для запуска нужен доступ на чтение этого объекта.

## Запуск в Docker

Из корня репозитория выполните:

```sh
docker compose up --build
```

Сервис `train` читает CSV через boto3, обучает Pipeline, выводит MAE и RMSE и записывает `model.pkl` в общий том. После успешного завершения обучения запускается `api`. При старте он загружает модель из того же тома. Документация API открывается по адресу `http://localhost:8000/docs`.

В другом терминале отправьте пример из `request.json`. Для Linux или macOS:

```sh
curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" --data-binary @request.json
```

Для Windows PowerShell:

```powershell
Invoke-RestMethod -Uri http://localhost:8000/predict -Method Post -ContentType application/json -InFile request.json
```

Для квартиры из примера модель вернула `{"price_gbp": 273.88}`. Для остановки сервисов выполните `docker compose down`.

Чтобы проверить порядок запуска, выполните `docker compose ps -a` до остановки проекта. Ожидаемые состояния: `train` — `Exited (0)`, `api` — `Up`. Пример запроса выше проверяет, что API смог прочитать модель из общего тома.

## Структура проекта

| Файл | Что в нём |
|---|---|
| `01_read_data.ipynb` | Две функции семинара. Чтение из S3, сохранение локальной копии и проверка перехода к ней при ошибке S3. |
| `01_training.ipynb` | Обучение и сравнение с медианой по MAE и RMSE. |
| `02_pipeline.ipynb` | Обучение Pipeline, сохранение и проверка совпадения прогнозов после загрузки. |
| `data_io.py`, `modeling.py` | Чтение S3, выбор признаков, разбиение и сборка модели. |
| `train.py`, `Dockerfile.train` | Обучение и сохранение модели. |
| `app.py`, `Dockerfile.api` | FastAPI и обработка запроса `POST /predict`. |
| `compose.yaml` | Порядок запуска и общий том для модели. |

## ДЗ2

В отдельном окружении Python 3.12 из корня проекта установите зависимости:

```sh
python -m pip install -r requirements-hw2.txt
```

Для работы с ноутбуками заполните `.env` по инструкции выше. Откройте нужный ноутбук в Jupyter из корня проекта, выберите это окружение и выполните ячейки сверху вниз. Для сравнения моделей откройте `03_mlflow.ipynb`. Ноутбук сравнивает два значения `min_samples_leaf` на одной тестовой выборке. Параметры и метрики сохраняются в `mlflow.db`, обученные Pipeline — в `mlruns/`. Таблица в конце показывает только два текущих запуска.

Для запуска только тестов достаточно установить `python -m pip install -r requirements-test.txt` и выполнить `pytest` из корня проекта. Тесты проверяют чтение CSV, обработку пропусков и новых районов, сохранение модели и ответ `POST /predict`. Данные создаются в тестах, запрос к S3 имитируется, а FastAPI запускается внутри TestClient.

При `push` и `pull_request` GitHub Actions устанавливает `requirements-test.txt` и запускает тот же `pytest` на Python 3.12. [Результаты проверок](https://github.com/ilmonax/airbnb-mlops-hw1/actions/workflows/tests.yml).

### Сравнение прогнозов

```sh
streamlit run streamlit_app.py
```

При открытии приложение читает два CSV из `examples/`. Это прогнозы модели с `min_samples_leaf=4` для тестовых объявлений за одну дату. В базовой группе жильё для 1–2 гостей, в новой — для 3 и более. На графиках можно сравнить доли объявлений в одинаковых ценовых интервалах и процентили цен.

В разделе «Загрузить свои прогнозы» можно открыть один CSV со столбцом `price_gbp`. Чтобы сравнить распределения, добавьте второй CSV. Для дашборда и тестов доступ к S3 не нужен.

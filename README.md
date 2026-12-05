# Цена ночи в Лондоне

Проект по ML/DLOps. Модель оценивает цену ночи в фунтах по району, типу жилья, координатам и вместимости объявления Inside Airbnb.

Схема проекта и критерии проверки взяты из задания курса «MLOps_Проект.pdf». Для чтения CSV использовано упражнение с двумя функциями из семинарского ноутбука «01_read_data.ipynb». Примеры упаковки FastAPI в контейнер есть в материалах семинара «docker_api.zip».

## Данные и результат

Учебный CSV лежит в Yandex Object Storage по адресу `s3://mlops26-course-bucket/prepared/train.csv`. В снимке от 21 марта 2026 года 5 724 объявления с уникальными ID. Из одного снимка 4 579 объявлений использованы для обучения, 1 145 — для теста. Разбиение случайное, `random_state=42`. Цель — `price`. ID объявления и дата снимка исключены из признаков.

| Модель | MAE, £ | RMSE, £ |
|---|---:|---:|
| Медиана цены на обучении | 133,75 | 324,77 |
| Случайный лес | 81,09 | 277,12 |

У леса средняя абсолютная ошибка меньше на £52,66 за ночь. Это оценка для других объявлений того же мартовского снимка.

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

## Ноутбуки

Для локального запуска используется Python 3.12. В активном виртуальном окружении выполните:

```sh
python -m pip install -r requirements.txt jupyterlab
python -m jupyterlab
```

Открывайте ноутбуки из корня репозитория и запускайте ячейки сверху вниз.

| Файл | Что в нём |
|---|---|
| `01_read_data.ipynb` | Две функции семинара. Чтение из S3, сохранение локальной копии и проверка перехода к ней при ошибке S3. |
| `01_training.ipynb` | Обучение и сравнение с медианой по MAE и RMSE. |
| `02_pipeline.ipynb` | Обучение Pipeline, сохранение и проверка совпадения прогнозов после загрузки. |
| `data_io.py`, `modeling.py` | Чтение S3, выбор признаков, разбиение и сборка модели. |
| `train.py`, `Dockerfile.train` | Обучение и сохранение модели. |
| `app.py`, `Dockerfile.api` | FastAPI и обработка запроса `POST /predict`. |
| `compose.yaml` | Порядок запуска и общий том для модели. |

Для запуска без Docker сначала выполните `python train.py`, затем `python -m uvicorn app:app --port 8000`. Артефакт модели, локальный CSV и ключи остаются вне Git.

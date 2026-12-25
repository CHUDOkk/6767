# FastAPI / Docker / CI

Учебный ML-сервис: REST API с простой логистической моделью, контейнеризацией, журналом событий и автоматическими тестами. Модель демонстрационная, без обучения на внешних данных.

## Запуск

```bash
docker compose up --build -d
docker compose ps
curl http://localhost:8000/healthz
curl -X POST http://localhost:8000/predict -H 'Content-Type: application/json' -d '{"x1":1,"x2":0}'
docker compose logs api
docker compose down
```

Swagger UI: http://localhost:8000/docs. Признаки x1 и x2 — числа от 0 до 1. Для примера выше ответ: score 0.880797, prediction 1, model_version v1. Некорректный запрос возвращает HTTP 422. Модель хранится в model/model.json; её SHA-256 доступен через /healthz. События без входных персональных данных сохраняются в data/events.jsonl, Docker Compose сохраняет журнал в именованном томе data.

## Локальный запуск без Docker

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## CI

GitHub Actions запускает модульные и HTTP-тесты при push/PR, затем собирает контейнер и проверяет его реальными HTTP-запросами. В случае ошибки теста workflow завершается с ненулевым кодом.

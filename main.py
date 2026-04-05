import logging
from fastapi import FastAPI
from app.database import engine, Base
from app.models import Customer
from app.queue_manager.broker import broker
from app.workers.email_consumer import EmailNotificationConsumer
from app.controllers import router as customer_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Lab 3: Async Message Queue", version="1.0.0")

app.include_router(customer_router)


@app.on_event("startup")
def startup():
    """
    При запуске приложения:
    1. Создаём очередь email.queue
    2. Запускаем потребителей (аналог @JmsListener с concurrency=3)
    """
    email_queue = broker.create_queue("email.queue")
    consumer = EmailNotificationConsumer()
    email_queue.start_consumer(handler=consumer.receive_welcome_email, concurrency=3)
    logger.info("Брокер запущен, потребители email.queue работают (concurrency=3)")


@app.get("/")
def root():
    return {
        "message": "Lab 3: Async Message Queue (JMS/ActiveMQ аналог)",
        "create_customer": "POST /api/v1/customers",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    print("=" * 60)
    print("Lab 3: Асинхронная обработка задач")
    print("Очередь: email.queue (3 потребителя)")
    print("Документация: http://localhost:8000/docs")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=8000)

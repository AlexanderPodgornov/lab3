import logging
from app.queue_manager.broker import broker

logger = logging.getLogger(__name__)


class NotificationProducer:
    """
    Аналог JMS Producer.
    Отправляет сообщения в очередь email_queue.
    Метод возвращает управление немедленно (fire-and-forget).
    """

    def __init__(self):
        self.email_queue = broker.get_queue("email.queue")

    def send_welcome_email(self, customer_id: int, email: str, first_name: str):
        """Отправка сообщения о необходимости отправить приветственное письмо"""
        message = {
            "customer_id": customer_id,
            "email": email,
            "first_name": first_name,
        }
        self.email_queue.put(message)
        logger.info(f"Fire-and-forget: сообщение для email='{email}' отправлено в очередь")

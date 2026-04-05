import time
import logging

logger = logging.getLogger(__name__)


class EmailNotificationConsumer:
    """
    Аналог JMS Consumer с @JmsListener.
    Обрабатывает сообщения из очереди email_queue асинхронно.
    """

    def receive_welcome_email(self, message: dict):
        """
        Аналог @JmsListener(destination = "${app.queue.email}")
        Имитация долгой операции отправки email (2 секунды).
        """
        customer_id = message.get("customer_id")
        email = message.get("email")
        first_name = message.get("first_name")

        logger.info(f"Получено сообщение для отправки email: customer_id={customer_id}, email={email}")

        try:
            # Имитация долгой операции (отправка email может занимать время)
            time.sleep(2)

            # Имитация отправки
            logger.info(
                f"[ИМИТАЦИЯ] Приветственное письмо отправлено на адрес: {email}\n"
                f"  Кому: {first_name}\n"
                f"  Тема: Добро пожаловать в наш сервис!\n"
                f"  Текст: Уважаемый {first_name}! Спасибо за регистрацию."
            )
            logger.info(f"Email успешно обработан для клиента ID: {customer_id}")

        except Exception as e:
            logger.error(f"Ошибка при отправке email: {e}")
            raise

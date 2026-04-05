import queue
import threading
import json
import logging
from datetime import datetime
from typing import Callable, Any

logger = logging.getLogger(__name__)


class MessageQueue:
    """
    Аналог JMS Queue (Point-to-Point).
    Каждое сообщение доставляется только одному потребителю.
    """

    def __init__(self, name: str, maxsize: int = 0):
        self.name = name
        self._queue = queue.Queue(maxsize=maxsize)
        self._consumers = []
        self._running = False

    def put(self, message: dict):
        """Отправка сообщения в очередь (Producer)"""
        message["_timestamp"] = datetime.now().isoformat()
        message["_queue"] = self.name
        self._queue.put(message)
        logger.info(f"[{self.name}] Сообщение отправлено: {message}")

    def get(self, timeout: float = 1.0) -> dict | None:
        """Получение сообщения из очереди (Consumer)"""
        try:
            return self._queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def task_done(self):
        """Подтверждение обработки сообщения"""
        self._queue.task_done()

    def start_consumer(self, handler: Callable[[dict], None], concurrency: int = 3):
        """Запуск потребителей (аналог @JmsListener с concurrency)"""
        self._running = True
        for i in range(concurrency):
            thread = threading.Thread(
                target=self._consume_loop,
                args=(handler,),
                name=f"{self.name}-consumer-{i}",
                daemon=True
            )
            thread.start()
            self._consumers.append(thread)
            logger.info(f"[{self.name}] Запущен потребитель #{i}")

    def _consume_loop(self, handler: Callable[[dict], None]):
        """Цикл обработки сообщений"""
        while self._running:
            message = self.get(timeout=1.0)
            if message:
                try:
                    handler(message)
                    self.task_done()
                except Exception as e:
                    logger.error(f"[{self.name}] Ошибка обработки: {e}")


class MessageTopic:
    """
    Аналог JMS Topic (Publish-Subscribe).
    Каждое сообщение доставляется всем подписчикам.
    """

    def __init__(self, name: str):
        self.name = name
        self._subscribers: list[Callable[[dict], None]] = []

    def subscribe(self, handler: Callable[[dict], None]):
        """Подписка на топик"""
        self._subscribers.append(handler)

    def publish(self, message: dict):
        """Публикация сообщения всем подписчикам"""
        message["_timestamp"] = datetime.now().isoformat()
        message["_topic"] = self.name
        logger.info(f"[{self.name}] Публикация: {message}")
        for handler in self._subscribers:
            try:
                threading.Thread(target=handler, args=(message,), daemon=True).start()
            except Exception as e:
                logger.error(f"[{self.name}] Ошибка у подписчика: {e}")


class QueueManager:
    """Менеджер очередей и топиков (аналог Message Broker)"""

    def __init__(self):
        self._queues: dict[str, MessageQueue] = {}
        self._topics: dict[str, MessageTopic] = {}

    def create_queue(self, name: str, maxsize: int = 0) -> MessageQueue:
        q = MessageQueue(name, maxsize)
        self._queues[name] = q
        return q

    def create_topic(self, name: str) -> MessageTopic:
        t = MessageTopic(name)
        self._topics[name] = t
        return t

    def get_queue(self, name: str) -> MessageQueue:
        return self._queues[name]

    def get_topic(self, name: str) -> MessageTopic:
        return self._topics[name]

    def start_all(self):
        """Запуск всех потребителей"""
        for q in self._queues.values():
            q.start_all = lambda: None  # потребители запускаются вручную


# Глобальный экземпляр брокера
broker = QueueManager()

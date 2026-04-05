from sqlalchemy.orm import Session
from typing import Optional, List
from fastapi import HTTPException

from app.models import Customer
from app.schemas import CustomerCreate, CustomerUpdate
from app.services.producer import NotificationProducer


class CustomerService:
    def __init__(self, db: Session, producer: NotificationProducer):
        self.db = db
        self.producer = producer

    def _get_or_404(self, customer_id: int) -> Customer:
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(status_code=404, detail=f"Customer with id {customer_id} not found")
        return customer

    def _check_email(self, email: str, exclude_id: Optional[int] = None):
        existing = self.db.query(Customer).filter(Customer.email == email).first()
        if existing and (exclude_id is None or existing.id != exclude_id):
            raise HTTPException(status_code=400, detail="Email already exists")

    def create_customer(self, data: CustomerCreate) -> Customer:
        """
        Создание клиента + асинхронная отправка welcome email.
        Метод возвращает управление немедленно, отправка email — в фоне.
        """
        self._check_email(data.email)

        customer = Customer(first_name=data.first_name, last_name=data.last_name, email=data.email)
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)

        # Асинхронно отправляем welcome email (fire-and-forget)
        self.producer.send_welcome_email(customer.id, customer.email, customer.first_name)

        return customer

    def get_customer(self, customer_id: int) -> Customer:
        return self._get_or_404(customer_id)

    def get_all_customers(self) -> List[Customer]:
        return self.db.query(Customer).all()

    def update_customer(self, customer_id: int, data: CustomerUpdate) -> Customer:
        customer = self._get_or_404(customer_id)
        if data.email and data.email != customer.email:
            self._check_email(data.email, customer_id)
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(customer, k, v)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def delete_customer(self, customer_id: int):
        customer = self._get_or_404(customer_id)
        self.db.delete(customer)
        self.db.commit()
        return {"message": "Customer deleted"}

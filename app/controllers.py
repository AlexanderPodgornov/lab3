from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas import CustomerCreate, CustomerUpdate, CustomerResponse
from app.services.customer_service import CustomerService
from app.services.producer import NotificationProducer

router = APIRouter(prefix="/api/v1/customers", tags=["Customer Management"])


def get_producer() -> NotificationProducer:
    return NotificationProducer()


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(
    data: CustomerCreate,
    db: Session = Depends(get_db),
    producer: NotificationProducer = Depends(get_producer)
):
    service = CustomerService(db, producer)
    return service.create_customer(data)


@router.get("", response_model=List[CustomerResponse])
def get_customers(db: Session = Depends(get_db)):
    service = CustomerService(db, NotificationProducer())
    return service.get_all_customers()


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    service = CustomerService(db, NotificationProducer())
    return service.get_customer(customer_id)


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(customer_id: int, data: CustomerUpdate, db: Session = Depends(get_db)):
    service = CustomerService(db, NotificationProducer())
    return service.update_customer(customer_id, data)


@router.delete("/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    service = CustomerService(db, NotificationProducer())
    return service.delete_customer(customer_id)

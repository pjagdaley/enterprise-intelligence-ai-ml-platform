
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate


def create_customer(
    db: Session,
    customer_data: CustomerCreate,
) -> Customer:

    existing_customer = db.scalar(
        select(Customer).where(
            Customer.email == str(customer_data.email)
        )
    )

    if existing_customer:
        raise ValueError("Customer email already exists")

    customer = Customer(
        first_name=customer_data.first_name,
        last_name=customer_data.last_name,
        email=str(customer_data.email),
        phone=customer_data.phone,
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer


def get_customer(
    db: Session,
    customer_id: str,
) -> Customer | None:

    return db.get(Customer, customer_id)


def list_customers(db: Session) -> list[Customer]:

    return list(
        db.scalars(
            select(Customer).order_by(Customer.created_at.desc())
        ).all()
    )

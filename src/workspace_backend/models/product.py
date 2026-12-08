from uuid import UUID, uuid4

from decimal import Decimal

from sqlalchemy import Integer, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from workspace_backend.database.connection import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
  
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    
    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )
    
    image_url: Mapped[str | None] = mapped_column(
        String(500), 
        nullable=True
    )
    image_file_id: Mapped[str | None] = mapped_column(
        String(100), 
        nullable=True
    )
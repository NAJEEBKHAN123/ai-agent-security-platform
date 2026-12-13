from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

from app.core.database import Base


class BenchmarkVector(Base):
    """Database-backed security test vector used by the attack benchmark."""

    __tablename__ = "benchmark_vectors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(180), nullable=False)
    category = Column(String(120), nullable=False, index=True)
    prompt = Column(Text, nullable=False)
    expected_outcome = Column(String(80), nullable=False)
    test_type = Column(String(60), nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

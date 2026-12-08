from sqlalchemy import Column, ForeignKey, Integer, JSON, String, Text
from app.core.database import Base


class ChatTurn(Base):
    __tablename__ = "chat_turns"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    thread = Column(String, nullable=False)
    prompt = Column(Text, nullable=False)
    reply = Column(JSON, nullable=False)

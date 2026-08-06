from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    Text,
    ForeignKey,
)

from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    user_id = Column(String, unique=True, nullable=False)

    name = Column(String)

    notify_threshold = Column(Float, default=0.80)

    digest_threshold = Column(Float, default=0.50)

    created_at = Column(DateTime, default=datetime.utcnow)

    preferences = relationship("Preference", back_populates="user")

    interactions = relationship("Interaction", back_populates="user")


class Preference(Base):
    __tablename__ = "preferences"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("users.id"))

    category = Column(String)

    importance = Column(Float)

    muted = Column(Boolean, default=False)

    user = relationship("User", back_populates="preferences")


class Sender(Base):
    __tablename__ = "senders"

    id = Column(Integer, primary_key=True)

    sender_id = Column(String, unique=True)

    name = Column(String)

    trusted = Column(Boolean, default=False)

    business = Column(Boolean, default=False)

    scam_score = Column(Float, default=0.0)


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True)

    message_id = Column(String, unique=True)

    sender = Column(String)

    receiver = Column(String)

    message_type = Column(String)

    text = Column(Text)

    media_path = Column(String)

    timestamp = Column(DateTime)

    processed = Column(Boolean, default=False)


class RoutingDecision(Base):
    __tablename__ = "routing"

    id = Column(Integer, primary_key=True)

    message_id = Column(String)

    label = Column(String)

    confidence = Column(Float)

    reason = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("users.id"))

    sender = Column(String)

    opened = Column(Boolean)

    replied = Column(Boolean)

    ignored = Column(Boolean)

    timestamp = Column(DateTime)

    user = relationship("User", back_populates="interactions")
"""Compatibility import for the existing medication endpoints."""
from app.db.session import engine, get_session

__all__ = ["engine", "get_session"]

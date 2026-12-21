
# A FEW THINGS ABOUT THIS MODULE:

# THIS MODULE MANAGES DATABASE SESSIONS!
# The important distinction is that 
# *** SessionLocal creates a session, 
# *** while get_db() provides a session to whoever needs it.

# INSTRUCTIONS:
# You should not import SessionLocal directly into ingest_source.py. Instead, pass the session into the workflow.
# You cannot simply call get_db() and expect to receive a Session object.

import os

from sqlalchemy import create_engine   # Create a database connection. 
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings # access the settings object from the config module to get the database URL and other configuration values.


# This module creates the database ENGINE and a SESSION factory:

# 1. ENGINE: the database connection manager
# Think of it as the component that knows how to communicate with your database.
# You generally create the engine once for your application.
# The engine knows:
# - Where your PostgreSQL database is.
# - How to connect to it.
# - How to manage database connections through a connection pool.
engine = create_engine(
    settings.database_url, 
    future=True, 
    pool_pre_ping=True
)

# 2. SESSION MAKER: the session factory ->  A FACTORY THAT CREATES SESSIONS 
# SOS: This IS NOT A db SESSION ITSELF. It is a factory that knows how to create database sessions using your engine.
# Every time you CALL SessionLocal(), you create a new SQLAlchemy session. --> db = SessionLocal()
SessionLocal = sessionmaker(
    bind=engine, 
    autoflush=False, 
    autocommit=False
)

# 3. BASE CLASS : declarative base class provided by SQLAlchemy.
class Base(DeclarativeBase):
    pass

# IMPORTANT: This func 'get_db()' becomes useful when running ingestion through a FastAPI endpoint. 
# A function that creates a Session and provides it to another component. See it contains the db = SessionLocal() --> this is the Session creator.
# Because get_db() uses yield, it is a generator. You cannot simply call get_db() and expect to receive a Session object.
def get_db():
    db = SessionLocal() # creation of Session. SQLAlchemy creates a session connected to your database engine.
    try:
        yield db        # generator
    except Exception:   # This helps when something fails mid-transaction.
        db.rollback()   # CANCELS uncommitted changes.
        raise
    finally:
        db.close()      # FREES the session RESOURCES.



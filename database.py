

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-a8dc73ff585b4dbf8c8d5504bfa39038-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAwNDUwNDAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU3MmYzLWMwMDEtNzJhZC04OGM4LTE0Yzg4MjJlMDJlZSJdfSwicnciOnsibnMiOlsiMDE5ZTcyZjMtYzAwMS03MmFkLTg4YzgtMTRjODgyMmUwMmVlIl19fSwicmlkIjoiZGI5NDlkNjQtYzdkYS00NTU5LWExMjMtODJkODA1NmFkNDNjIn0.D5acQa_zKVEmu_AuCb-x4DKqeT6GugRoillxYcFNRQEjdfJTnpVt2BMr6FiLXzQ0ZgzsMU56gzCAS9gD8CQNAg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()


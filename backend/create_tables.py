
from app.database import engine, Base
from app import models

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")

for table_name in Base.metadata.tables:
    print("-", table_name)

from app.database import Base, engine
from app.models.lead import Lead

Base.metadata.create_all(bind=engine)

print("Database initialized successfully!")
print("Lead table created successfully!")
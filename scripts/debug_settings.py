from app.core.config import settings


print("Database user:", settings.postgres_user)
print("Database host:", settings.postgres_host)
print("Database port:", settings.postgres_port)
print("Database name:", settings.postgres_db)
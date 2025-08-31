import requests
import datetime
from sqlalchemy import create_engine, text

# Configuration
db_path = 'backend/immob_dev.sqlite'
engine = create_engine(f'sqlite:///{db_path}')

try:
    with engine.connect() as connection:
        # Test a simple update similar to login
        update_query = text("UPDATE users SET last_login = :now WHERE id = 1")
        now = datetime.datetime.now()
        connection.execute(update_query, {'now': now})
        connection.commit()
        print("Update successful. Database is not locked.")
except Exception as e:
    print(f"Error during update: {str(e)}")
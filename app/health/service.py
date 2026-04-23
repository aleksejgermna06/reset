from sqlalchemy import text, inspect

from app import db


class HealthService:
    def check_db_connection(self) -> bool:
        try:
            db.session.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    def get_tables_count(self) -> int:
        inspector = inspect(db.engine)
        return len(inspector.get_table_names())


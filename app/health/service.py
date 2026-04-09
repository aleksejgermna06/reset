from sqlalchemy import text

from app import db


class HealthService:
    def check_db_connection(self) -> bool:
        try:
            db.session.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    def get_tables_count(self) -> int:
        result = db.session.execute(text("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public'"))
        return result.scalar()


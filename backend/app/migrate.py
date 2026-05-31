import logging

from sqlalchemy import inspect, text

from app.database import engine

logger = logging.getLogger(__name__)

POST_COLUMNS = {
    "status": "VARCHAR(20) NOT NULL DEFAULT 'new'",
    "service_type": "VARCHAR(32) NOT NULL DEFAULT 'passport'",
    "service_id": "INTEGER REFERENCES services(id)",
}


def run_migrations() -> None:
    inspector = inspect(engine)
    tables = inspector.get_table_names()

    if "comments" in tables:
        with engine.begin() as conn:
            conn.execute(text("DROP TABLE comments"))
            logger.info("Dropped obsolete table comments")

    if "posts" not in tables:
        return
    existing = {col["name"] for col in inspector.get_columns("posts")}
    with engine.begin() as conn:
        for name, ddl in POST_COLUMNS.items():
            if name not in existing:
                conn.execute(text(f"ALTER TABLE posts ADD COLUMN {name} {ddl}"))
                logger.info("Added column posts.%s", name)

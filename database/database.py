import sqlite3
from pathlib import Path

DATABASE_PATH = Path("database/star_ai.db")


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT,
            link TEXT NOT NULL UNIQUE,
            source TEXT,
            topic TEXT,
            published TEXT,
            processed INTEGER NOT NULL DEFAULT 0,
            posted INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Upgrade older databases by adding the content column if missing
    cursor.execute("PRAGMA table_info(articles)")
    columns = [column[1] for column in cursor.fetchall()]

    if "content" not in columns:
        cursor.execute(
            """
            ALTER TABLE articles
            ADD COLUMN content TEXT
            """
        )

    connection.commit()
    connection.close()


def save_article(article, topic):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT OR IGNORE INTO articles (
            title,
            content,
            link,
            source,
            topic,
            published
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            article["title"],
            article.get("content", ""),
            article["link"],
            article["source"],
            topic,
            article["published"],
        ),
    )

    was_inserted = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return was_inserted


def article_exists(link):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT 1 FROM articles WHERE link = ? LIMIT 1",
        (link,),
    )

    exists = cursor.fetchone() is not None

    connection.close()

    return exists


def get_unprocessed_articles(limit=20):
    connection = get_connection()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            title,
            content,
            link,
            source,
            topic,
            published
        FROM articles
        WHERE processed = 0
        ORDER BY created_at ASC
        LIMIT ?
        """,
        (limit,),
    )

    rows = cursor.fetchall()

    connection.close()

    return [dict(row) for row in rows]


def mark_article_processed(article_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE articles
        SET processed = 1
        WHERE id = ?
        """,
        (article_id,),
    )

    connection.commit()
    connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Star AI database initialized successfully.")
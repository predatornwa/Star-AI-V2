import sqlite3
from pathlib import Path


DATABASE_PATH = Path(
    "database/star_ai.db"
)


LEGACY_TOPIC_NEWSROOM_MAP = {
    "Technology": "tech",
    "Artificial Intelligence": "ai",
    "AI": "ai",
    "Space": "space",
    "Sports": "sports",
    "Football": "sports",
    "Tennis": "sports",
    "Motorsport": "sports",
    "Anime": "anime",
    "Movies": "movies",
    "Gaming": "gaming",
}


def get_connection():
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    return sqlite3.connect(
        DATABASE_PATH
    )


def initialize_database():
    """
    Create or upgrade the Star AI article database.

    Existing databases are upgraded safely without
    deleting previously collected articles.
    """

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
            newsroom TEXT,
            published TEXT,
            processed INTEGER NOT NULL DEFAULT 0,
            posted INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # ---------------------------------
    # Upgrade older databases
    # ---------------------------------

    cursor.execute(
        "PRAGMA table_info(articles)"
    )

    columns = [
        column[1]
        for column in cursor.fetchall()
    ]

    if "content" not in columns:
        cursor.execute(
            """
            ALTER TABLE articles
            ADD COLUMN content TEXT
            """
        )

    if "newsroom" not in columns:
        cursor.execute(
            """
            ALTER TABLE articles
            ADD COLUMN newsroom TEXT
            """
        )

    # ---------------------------------
    # Migrate existing article rows
    # ---------------------------------

    for topic, newsroom in (
        LEGACY_TOPIC_NEWSROOM_MAP.items()
    ):
        cursor.execute(
            """
            UPDATE articles
            SET newsroom = ?
            WHERE topic = ?
              AND (
                    newsroom IS NULL
                    OR TRIM(newsroom) = ''
                  )
            """,
            (
                newsroom,
                topic,
            ),
        )

    connection.commit()
    connection.close()


def save_article(
    article,
    topic,
):
    """
    Save a collected article.

    Duplicate article URLs are ignored.
    """

    connection = get_connection()
    cursor = connection.cursor()

    newsroom = str(
        article.get(
            "newsroom",
            "",
        )
        or ""
    ).strip().lower()

    if not newsroom:
        newsroom = (
            LEGACY_TOPIC_NEWSROOM_MAP.get(
                str(topic),
                "",
            )
        )

    cursor.execute(
        """
        INSERT OR IGNORE INTO articles (
            title,
            content,
            link,
            source,
            topic,
            newsroom,
            published
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            article["title"],
            article.get(
                "content",
                "",
            ),
            article["link"],
            article["source"],
            topic,
            newsroom,
            article["published"],
        ),
    )

    was_inserted = (
        cursor.rowcount > 0
    )

    connection.commit()
    connection.close()

    return was_inserted


def article_exists(link):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT 1
        FROM articles
        WHERE link = ?
        LIMIT 1
        """,
        (link,),
    )

    exists = (
        cursor.fetchone()
        is not None
    )

    connection.close()

    return exists


def get_unprocessed_articles(
    limit=20,
    newsroom=None,
):
    """
    Return unprocessed articles.

    When newsroom is supplied, only articles belonging
    to that newsroom are returned.
    """

    connection = get_connection()

    connection.row_factory = (
        sqlite3.Row
    )

    cursor = connection.cursor()

    if newsroom:

        newsroom = str(
            newsroom
        ).strip().lower()

        cursor.execute(
            """
            SELECT
                id,
                title,
                content,
                link,
                source,
                topic,
                newsroom,
                published
            FROM articles
            WHERE processed = 0
              AND LOWER(newsroom) = ?
            ORDER BY created_at ASC
            LIMIT ?
            """,
            (
                newsroom,
                limit,
            ),
        )

    else:

        cursor.execute(
            """
            SELECT
                id,
                title,
                content,
                link,
                source,
                topic,
                newsroom,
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

    return [
        dict(row)
        for row in rows
    ]


def mark_article_processed(
    article_id,
):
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

    print(
        "Star AI database initialized successfully."
    )
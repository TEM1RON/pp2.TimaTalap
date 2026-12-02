import psycopg2
from config import DB_CONFIG


class Database:
    def __init__(self):
        self.conn = None
        self.connect()
        if self.conn:
            self.init_tables()

    def connect(self):
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.conn.autocommit = True
        except Exception as e:
            print(f"[DB Error] Failed to connect to PostgreSQL: {repr(e)}")
            self.conn = None

    def init_tables(self):
        query = """
        CREATE TABLE IF NOT EXISTS players (
            id       SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS game_sessions (
            id            SERIAL PRIMARY KEY,
            player_id     INTEGER REFERENCES players(id) ON DELETE CASCADE,
            score         INTEGER   NOT NULL,
            level_reached INTEGER   NOT NULL,
            played_at     TIMESTAMP DEFAULT NOW()
        );
        """
        with self.conn.cursor() as cur:
            cur.execute(query)

    def get_or_create_player(self, username: str) -> int | None:
        if not self.conn:
            return None
        username = username.strip() or "Player"
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO players (username)
                VALUES (%s)
                ON CONFLICT (username) DO UPDATE SET username = EXCLUDED.username
                RETURNING id;
                """,
                (username,),
            )
            return cur.fetchone()[0]

    def save_session(self, username: str, score: int, level_reached: int):
        if not self.conn:
            return
        player_id = self.get_or_create_player(username)
        if player_id is None:
            return
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO game_sessions (player_id, score, level_reached)
                VALUES (%s, %s, %s);
                """,
                (player_id, score, level_reached),
            )

    def get_personal_best(self, username: str) -> int:
        if not self.conn:
            return 0
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT COALESCE(MAX(gs.score), 0)
                FROM game_sessions gs
                JOIN players p ON p.id = gs.player_id
                WHERE p.username = %s;
                """,
                (username.strip() or "Player",),
            )
            return cur.fetchone()[0]

    def get_top_10(self) -> list[tuple]:
        if not self.conn:
            return []
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT p.username, gs.score, gs.level_reached,
                       TO_CHAR(gs.played_at, 'YYYY-MM-DD HH24:MI')
                FROM game_sessions gs
                JOIN players p ON p.id = gs.player_id
                ORDER BY gs.score DESC, gs.level_reached DESC, gs.played_at ASC
                LIMIT 10;
                """
            )
            return cur.fetchall()
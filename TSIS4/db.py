import psycopg2
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT


def connect():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )


def create_tables():
    connection = connect()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS game_sessions (
            id SERIAL PRIMARY KEY,
            player_id INTEGER REFERENCES players(id),
            score INTEGER NOT NULL,
            level_reached INTEGER NOT NULL,
            played_at TIMESTAMP DEFAULT NOW()
        )
    """)

    connection.commit()
    cursor.close()
    connection.close()


def save_result(username, score, level):
    connection = connect()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO players (username) VALUES (%s) "
        "ON CONFLICT (username) DO NOTHING",
        (username,)
    )

    cursor.execute(
        "SELECT id FROM players WHERE username = %s",
        (username,)
    )
    player_id = cursor.fetchone()[0]

    cursor.execute(
        "INSERT INTO game_sessions (player_id, score, level_reached) "
        "VALUES (%s, %s, %s)",
        (player_id, score, level)
    )

    connection.commit()
    cursor.close()
    connection.close()


def get_leaderboard():
    connection = connect()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT players.username, game_sessions.score,
               game_sessions.level_reached, game_sessions.played_at
        FROM game_sessions
        JOIN players ON players.id = game_sessions.player_id
        ORDER BY game_sessions.score DESC, game_sessions.played_at ASC
        LIMIT 10
    """)

    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def get_personal_best(username):
    connection = connect()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT MAX(game_sessions.score)
        FROM game_sessions
        JOIN players ON players.id = game_sessions.player_id
        WHERE players.username = %s
    """, (username,))

    result = cursor.fetchone()[0]
    cursor.close()
    connection.close()
    return result or 0

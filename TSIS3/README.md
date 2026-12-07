# TSIS 4 - Snake Game

## Files
- `main.py` - menus and main game loop
- `game.py` - snake, food, power-ups and obstacles
- `db.py` - PostgreSQL functions and table creation
- `config.py` - PostgreSQL connection settings
- `settings.json` - local game settings

## 1. Install packages

```bash
python3 -m pip install pygame psycopg2-binary
```

## 2. Create a PostgreSQL database

Open PostgreSQL / pgAdmin and create a database named:

```sql
CREATE DATABASE snake_game;
```

The game creates the `players` and `game_sessions` tables automatically.

## 3. Set the database password

Open `config.py` and change `DB_PASSWORD` to your PostgreSQL password.
Also change DB_USER or DB_NAME if your setup uses different values.

## 4. Run

```bash
python3 main.py
```

## Controls
- Arrow keys - move the snake
- Enter - start from the main menu / retry after game over
- Mouse - use menu buttons

## Notes
- Food disappears after 5 seconds and has 1, 2 or 5 points.
- Poison shortens the snake by 2 segments.
- Speed and Slow power-ups last 5 seconds.
- Shield protects against one collision.
- Power-ups disappear after 8 seconds.
- Obstacles appear from level 3.
- Sound can be switched in settings; sound effects are not included.

## GitHub

```bash
git init
git add .
git commit -m "Complete TSIS 4 Snake Game"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```


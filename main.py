import sqlite3
import psycopg2

sqlite_conn = sqlite3.connect('events.db')
sqlite_cur = sqlite_conn.cursor()

sqlite_cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);
""")
sqlite_cur.execute("""
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL
);
""")
sqlite_cur.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    event_id INTEGER,
    price REAL,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(event_id) REFERENCES events(id)
);
""")

sqlite_cur.executemany("INSERT INTO users (name) VALUES (?)", [
    ('Ivan',), ('Olga',), ('Petro',), ('Anna',), ('Sergiy',)
])
sqlite_cur.executemany("INSERT INTO events (title) VALUES (?)", [
    ('Concert',), ('Conference',), ('Workshop',)
])
sqlite_cur.executemany("INSERT INTO tickets (user_id, event_id, price) VALUES (?, ?, ?)", [
    (1, 1, 600), (2, 1, 450), (3, 2, 700), (4, 2, 300), (5, 3, 800),
    (1, 2, 550), (2, 3, 200), (3, 1, 650), (4, 3, 900), (5, 2, 400),
    (1, 3, 1000), (2, 2, 350)
])
sqlite_conn.commit()

print("SQLite: Всі квитки з назвою заходу та іменем користувача:")
for row in sqlite_cur.execute("""
SELECT tickets.id, users.name, events.title, tickets.price
FROM tickets
JOIN users ON tickets.user_id = users.id
JOIN events ON tickets.event_id = events.id
"""):
    print(row)

print("\nSQLite: Заходи, на які продано більше 5 квитків:")
for row in sqlite_cur.execute("""
SELECT events.title, COUNT(tickets.id) as sold
FROM tickets
JOIN events ON tickets.event_id = events.id
GROUP BY events.id
HAVING sold > 5
"""):
    print(row)

print("\nSQLite: Користувачі, які купили квитки дорожче 500 грн:")
for row in sqlite_cur.execute("""
SELECT DISTINCT users.name
FROM tickets
JOIN users ON tickets.user_id = users.id
WHERE tickets.price > 500
"""):
    print(row)

sqlite_conn.close()

pg_conn = psycopg2.connect(
    dbname="db", user="user", password="password", host="localhost"
)
pg_cur = pg_conn.cursor()

pg_cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL
);
""")
pg_cur.execute("""
CREATE TABLE IF NOT EXISTS events (
    id SERIAL PRIMARY KEY,
    title VARCHAR NOT NULL
);
""")
pg_cur.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    event_id INTEGER REFERENCES events(id),
    price REAL
);
""")

pg_cur.executemany("INSERT INTO users (name) VALUES (%s)", [
    ('Ivan',), ('Olga',), ('Petro',), ('Anna',), ('Sergiy',)
])
pg_cur.executemany("INSERT INTO events (title) VALUES (%s)", [
    ('Concert',), ('Conference',), ('Workshop',)
])
pg_cur.executemany("INSERT INTO tickets (user_id, event_id, price) VALUES (%s, %s, %s)", [
    (1, 1, 600), (2, 1, 450), (3, 2, 700), (4, 2, 300), (5, 3, 800),
    (1, 2, 550), (2, 3, 200), (3, 1, 650), (4, 3, 900), (5, 2, 400),
    (1, 3, 1000), (2, 2, 350)
])
pg_conn.commit()

print("\nPostgreSQL: Всі квитки з назвою заходу та іменем користувача:")
pg_cur.execute("""
SELECT tickets.id, users.name, events.title, tickets.price
FROM tickets
JOIN users ON tickets.user_id = users.id
JOIN events ON tickets.event_id = events.id
""")
for row in pg_cur.fetchall():
    print(row)

print("\nPostgreSQL: Заходи, на які продано більше 5 квитків:")
pg_cur.execute("""
SELECT events.title, COUNT(tickets.id) as sold
FROM tickets
JOIN events ON tickets.event_id = events.id
GROUP BY events.id
HAVING COUNT(tickets.id) > 5
""")
for row in pg_cur.fetchall():
    print(row)

print("\nPostgreSQL: Користувачі, які купили квитки дорожче 500 грн:")
pg_cur.execute("""
SELECT DISTINCT users.name
FROM tickets
JOIN users ON tickets.user_id = users.id
WHERE tickets.price > 500
""")
for row in pg_cur.fetchall():
    print(row)

pg_conn.close()
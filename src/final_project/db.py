from contextlib import closing
import datetime
import sqlite3
import mssql_python
from flask import Flask, g
from .__constants import CONNECTION_STRING_VARIABLE, SESSION_LIFETIME_SECONDS
import os

_DATABASE_NAME = "testing.db"

def connect(db_name):
    returner = sqlite3.connect(db_name)
    returner.row_factory = sqlite3.Row
    return returner

class Database:
    def __init__(self, db_name):
        if type(db_name == mssql_python.Connection):
            self.conn = db_name
            return
        self.conn = connect(db_name)
        self.create_tables()

    def close(self) -> None:
        """Close the connection.

        With mssql-python, "closing" actually hands the connection back to the
        driver's built-in connection pool, so the next request can reuse it
        instead of logging in to Azure all over again. Anything that was not
        committed is rolled back.
        """
        self.conn.close()
    
    def create_tables(self):
        with self.conn:
            self.conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            displayname TEXT NOT NULL,
            profilepic TEXT,
            last_login DATETIME
            )""")
            self.conn.execute("""
            CREATE TABLE IF NOT EXISTS files (
            file_id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL,
            creator_id INTEGER NOT NULL,
            contents TEXT,
            isPublic INT NOT NULL DEFAULT 0,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            last_modified_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            self.conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
            sessionid INTEGER PRIMARY KEY AUTOINCREMENT,
            userid INTEGER NOT NULL,
            expiry DATETIME NOT NULL
            )""")

    def add_user(self, username, hashed_pwd, displayname):
        try:
            with closing(self.conn.cursor()) as cursor:
                cursor.execute(
                "INSERT INTO users (username, password, displayname) VALUES (?, ?, ?)",
                (username, hashed_pwd, displayname)
                )
            #self.update_last_login(username)
            return True
        except sqlite3.IntegrityError:
            return False

    def remove_user(self, user_id: int):
        try:
            with closing(self.conn.cursor()) as cursor:
                cursor.execute(
                "DELETE FROM users WHERE id = ?",
                (user_id,)
                )
                cursor.execute(
                "DELETE FROM files WHERE creator_id = ?",
                (user_id,)
                )
                cursor.execute(
                "DELETE FROM sessions WHERE userid = ?",
                (user_id,)
                )
            #self.update_last_login(username)
            return True
        except sqlite3.IntegrityError:
            return False
        
    def get_password(self, username: str) -> str | None:
        with closing(self.conn.cursor()) as cursor:
            row = cursor.execute("SELECT password FROM users WHERE username = ?",(username,)).fetchone()
            return row[0] if row is not None else None

    def get_user(self, user_id: int):
            with closing(self.conn.cursor()) as cursor:
                row = cursor.execute("SELECT * FROM users WHERE id = ?",(user_id,)).fetchone()
                return row

    def get_login_info(self, username: str):
        """Return the row for this user, or None if there is no such user."""
        with closing(self.conn.cursor()) as cursor:
            return cursor.execute(
                "SELECT id, password, displayname, last_login FROM users WHERE username = ?",
                (username,)
            ).fetchone()

    def username_exists(self, username: str) -> bool:
        """Return True if a user with this username is already in the database."""
        with closing(self.conn.cursor()) as cursor:
            returner = cursor.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone()
            return returner is not None

    def update_last_login(self, username: str) -> None:
        """Update the last login time for the specified user."""
        with self.conn:
                self.conn.execute(
                "UPDATE users SET last_login = ? WHERE username = ?",
                (datetime.datetime.now(), username)
            )
        self.conn.commit()

    def set_profile_pic(self, link:str):
            try:
                with self.conn:
                    self.conn.execute(
                    "INSERT INTO users profilepic VALUES "+link
                    )
                return True
            except sqlite3.IntegrityError:
                return False

    def create_session(self, user_id: int) -> str:
        """Add a session for this user to the Sessions table and return its ID.

        The database generates the ID (the NEWID() default on the sessionid
        column), and OUTPUT INSERTED.sessionid hands it back to us.
        """
        with closing(self.conn.cursor()) as cursor:
                cursor.execute(
                """
                INSERT INTO Sessions (userid, expiry)
                VALUES (?, ?)
                """,
                (
                    user_id,
                    datetime.datetime.now() + datetime.timedelta(seconds=SESSION_LIFETIME_SECONDS),
                )
                )
                session_id = str(self.conn.execute("SELECT sessionid FROM sessions WHERE userid = ?", (user_id,)).fetchall()[-1][0])
        self.conn.commit()
        return session_id

    def delete_session(self, session_id: int) -> None:
        """Remove a session from the Sessions table."""
        with closing(self.conn.cursor()) as cursor:
                cursor.execute("DELETE FROM Sessions WHERE sessionid = ?", (session_id,))
        self.conn.commit()

    def delete_all_sessions(self, session_id: str) -> None:
        """Remove all sessions for the user associated with the given session ID."""
        with closing(self.conn.cursor()) as cursor:
                cursor.execute("DELETE FROM Sessions WHERE userid = (SELECT userid FROM Sessions WHERE sessionid = ?)", (session_id,))
        self.conn.commit()

    def get_session_user(self, session_id: int):
        """Return the logged-in user's info for a session, or None if the session doesn't exist."""
        try:
            with closing(self.conn.cursor()) as cursor:
                user = cursor.execute(
                """
                SELECT users.id, users.username, users.displayname, users.last_login, users.profilepic,
                       Sessions.sessionid, Sessions.expiry
                FROM Sessions
                JOIN users ON users.id = Sessions.userid
                WHERE Sessions.sessionid = ?
                """,
                (session_id,),
                ).fetchone()
                if not(user):
                    return None
                if datetime.datetime.strptime(str(user['expiry'])[:str(user['expiry']).rfind('.')], "%Y-%m-%d %H:%M:%S") < datetime.datetime.now():
                    self.delete_session(session_id)
                    return None
                return user
        except sqlite3.IntegrityError:
            return None
    
    def get_user_id(self, username: str) -> int | None:
        with closing(self.conn.cursor()) as cursor:
            row = cursor.execute("SELECT id FROM users WHERE username = ?",(username,)).fetchone()
            return row[0] if row is not None else None

    def create_file(self, file_name: str, creator_id: int, public: bool, contents: str):
        try:
            with closing(self.conn.cursor()) as cursor:
                cursor.execute(
                    "INSERT INTO files (file_name, creator_id, isPublic, contents) VALUES ('"+file_name+"',?,?,?)",
                    (creator_id, int(public), contents)
                )
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def modify_file(self, user_id: int, file_name: str, new_contents: str):
        try:
            file_id = -1
            for i in self.get_files_by_user(user_id):
                if i.file_name == file_name:
                    file_id = i.file_id
                    continue
            if file_id == -1:
                return False
            with closing(self.conn.cursor()) as cursor:
                cursor.execute(
                    "UPDATE files SET contents = ?, last_modified_at = CURRENT_TIMESTAMP WHERE file_id = ?",
                    (new_contents, file_id,)
                )
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def get_file_by_id(self, file_id: int):
        with closing(self.conn.cursor()) as cursor:
            row = cursor.execute("SELECT * FROM files WHERE file_id = ?", (file_id,)).fetchone()
            return row if row is not None else None

    def get_files_by_user(self, user_id: int):
        with closing(self.conn.cursor()) as cursor:
            rows = cursor.execute("SELECT * FROM files WHERE creator_id = ?", (user_id,)).fetchall()
            return rows

    def delete_file(self, file_id: int):
        try:
            with closing(self.conn.cursor()) as cursor:
                cursor.execute("DELETE FROM files WHERE file_id = ?", (file_id,))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def get_public_files(self):
        with closing(self.conn.cursor()) as cursor:
            rows = cursor.execute("SELECT * FROM files WHERE isPublic = 1").fetchall()
            return rows

def get_db() -> Database:
    """Return this request's Database, connecting on first use."""
    if "db" not in g:
        g.db = Database(mssql_python.connect(os.environ[CONNECTION_STRING_VARIABLE]))
    return g.db

def close_db(exception: BaseException | None = None) -> None:
    """Close this request's Database, if the request opened one.

    Flask calls this automatically at the end of every request (see setup_for_app).
    Flask passes in the exception that ended the request (or None), which we
    don't need, but the function still has to accept it.
    """
    db = g.pop("db", None)
    if db is not None:
        db.close()


def setup_for_app(app: Flask) -> None:
    """Hook the database into the app. Call this from create_app()."""
    app.teardown_appcontext(close_db)

def changeDB(name: str):
    _DATABASE_NAME = name
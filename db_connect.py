<<<<<<< HEAD
import os
import sqlite3
from contextlib import contextmanager


def initialize_auth_database(database_path):
    directory = os.path.dirname(database_path)
    if directory:
        os.makedirs(directory, exist_ok=True)

    connection = sqlite3.connect(database_path)
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                student_id TEXT PRIMARY KEY,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                session_token TEXT
            )
            """
        )
        columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(accounts)")
        }
        if "session_token" not in columns:
            connection.execute(
                "ALTER TABLE accounts ADD COLUMN session_token TEXT"
            )
        connection.commit()
    finally:
        connection.close()


@contextmanager
def connect_to_database(database_path):
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()
=======
import os
import sqlite3
from contextlib import contextmanager


def initialize_auth_database(database_path):
    directory = os.path.dirname(database_path)
    if directory:
        os.makedirs(directory, exist_ok=True)

    connection = sqlite3.connect(database_path)
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                student_id TEXT PRIMARY KEY,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL
            )
            """
        )
        connection.commit()
    finally:
        connection.close()


@contextmanager
def connect_to_database(database_path):
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()
>>>>>>> 6b326c416d61df3ac47589aac4fe5bd2c4db3750

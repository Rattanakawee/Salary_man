import sqlite3

def get_connection():
    return sqlite3.connect("p_management.db")
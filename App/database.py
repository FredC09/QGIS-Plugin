import mysql.connector
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError


def connect_database():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="account_system",
        use_pure=True
    )

    return connection



ph = PasswordHasher()


def hash_password(password):
    return ph.hash(password)


def verify_password(password, password_hash):
    try:
        return ph.verify(password_hash, password)

    except VerifyMismatchError:
        return False
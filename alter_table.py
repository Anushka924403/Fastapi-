import sqlite3
import os

# Connect to the existing database
conn = sqlite3.connect("students.db")
cursor = conn.cursor()

try:
    # Check whether students table exists
    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name='students'
    """)

    if cursor.fetchone() is None:
        raise Exception("Students table does not exist!")

    # Check whether users table exists
    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table' AND name='users'
    """)

    if cursor.fetchone() is None:
        raise Exception("Users table does not exist!")

    # Get existing student table columns
    cursor.execute("PRAGMA table_info(students)")
    columns = [column[1] for column in cursor.fetchall()]

    # Add user_id only if it does not already exist
    if "user_id" not in columns:

        cursor.execute("""
            ALTER TABLE students
            ADD COLUMN user_id INTEGER REFERENCES users(id)
        """)

        print("user_id column added successfully!")

    else:
        print("user_id column already exists!")

    conn.commit()

    # Display updated columns
    print("\nUpdated Students Table Columns:")

    cursor.execute("PRAGMA table_info(students)")

    for column in cursor.fetchall():
        print(column[1])

    # Count records without an assigned owner
    cursor.execute("""
        SELECT COUNT(*) FROM students
        WHERE user_id IS NULL
    """)

    unassigned = cursor.fetchone()[0]

    print("\nStudent records without an assigned owner:", unassigned)

except Exception as e:
    conn.rollback()
    print("Error:", e)

finally:
    conn.close()
# import sqlite3

# # Connect to database
# conn = sqlite3.connect("students.db")

# cursor = conn.cursor()

# # Add new columns
# cursor.execute("ALTER TABLE students ADD COLUMN email VARCHAR(100)")
# cursor.execute("ALTER TABLE students ADD COLUMN phone VARCHAR(15)")
# cursor.execute("ALTER TABLE students ADD COLUMN gender VARCHAR(20)")
# cursor.execute("ALTER TABLE students ADD COLUMN address VARCHAR(200)")

# # Save changes
# conn.commit()

# print("Columns added successfully!")

# conn.close()

import sqlite3

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(students)")

for column in cursor.fetchall():
    print(column[1])

conn.close()
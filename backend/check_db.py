import sqlite3

conn = sqlite3.connect("users.db") 
cursor = conn.cursor()

cursor.execute("SELECT * FROM emergency_contacts")
contacts = cursor.fetchall()

if contacts:
    for contact in contacts:
        print(contact)
else:
    print("No emergency contacts found.")

conn.close()

from fastapi import FastAPI, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import bcrypt
import uuid
from twilio.rest import Client
from fastapi import Path
import smtplib
from email.mime.text import MIMEText

app = FastAPI()

# CORS (adjust allow_origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ContactData(BaseModel):
    name: str
    email: str
    message: str

@app.post("/api/contact-us/")
async def contact_us(data: ContactData):
    try:
        msg = MIMEText(f"Name: {data.name}\nEmail: {data.email}\n\nMessage:\n{data.message}")
        msg["Subject"] = "New Contact Form Submission"
        msg["From"] = "yourgmail@gmail.com"
        msg["To"] = "pavisaravanan.2006@gmail.com"

        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login("yourgmail@gmail.com", "your-app-password")  # Use app password
        server.send_message(msg)
        server.quit()

        return {"message": "Email sent successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {e}")

# DB Path
DATABASE_PATH = r"C:\Users\PC\OneDrive\Desktop\womenmodifed\users.db"

# Utility: Get DB connection
def get_db_connection():
    return sqlite3.connect(DATABASE_PATH, check_same_thread=False)

# Models
class User(BaseModel):
    email: str
    password: str

class EmergencyContact(BaseModel):
    user_id: int
    name: str
    phone: str

# Utility: Hashing and verifying passwords
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

# Create DB Tables
def create_tables():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS emergency_contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        """)
        conn.commit()

create_tables()

def send_sms(to: str, message: str):
    try:
        # Twilio Credentials
        account_sid =os.getenv("TWILIO_ACCOUNT_SID")
        auth_token =os.getenv("TWILIO_AUTH_TOKEN")
        from_phone = '+12729991610'



        client = Client(account_sid, auth_token)
        print(f"Sending message to: {to}, Message: {message}")  # Debug log

        message = client.messages.create(
            body=message,
            from_=from_phone,
            to=to
        )
        print(f"Message sent. SID: {message.sid}")  # Debug log
        return message.sid

    except Exception as e:
        print(f"Error sending SMS: {e}")  # Debug log
        raise HTTPException(status_code=500, detail="Error sending SMS")

# Route: Register
@app.post("/api/register/")
async def register_user(user: User):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            hashed_pwd = hash_password(user.password)
            cursor.execute("INSERT INTO users (email, password) VALUES (?, ?)", (user.email, hashed_pwd))
            conn.commit()
            return {"message": "User registered successfully"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Email already exists")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registration error: {str(e)}")

# Route: Login
@app.post("/api/login/")
async def login_user(user: User):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, password FROM users WHERE email = ?", (user.email,))
            existing_user = cursor.fetchone()

        if existing_user and verify_password(user.password, existing_user[1]):
            return {
                "message": "Login successful",
                "id": existing_user[0],
                "email": user.email,
                "access_token": str(uuid.uuid4()),
                "token_type": "bearer"
            }
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login error: {str(e)}")

# Route: Add emergency contact
@app.post("/api/emergency-contacts/")
async def add_emergency_contact(contact: EmergencyContact):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE id = ?", (contact.user_id,))
            user = cursor.fetchone()

            if not user:
                raise HTTPException(status_code=404, detail="User not found")

            cursor.execute(
                "INSERT INTO emergency_contacts (user_id, name, phone) VALUES (?, ?, ?)",
                (contact.user_id, contact.name, contact.phone)
            )
            conn.commit()
            return {"message": "Emergency contact added successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error adding contact: {str(e)}")

# Route: Get emergency contacts (by user_id, NOT email!)
@app.get("/api/emergency-contacts/{user_id}")
async def get_emergency_contacts(user_id: int):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name, phone FROM emergency_contacts WHERE user_id = ?", (user_id,))
            contacts = cursor.fetchall()
        return [{"name": name, "phone": phone} for name, phone in contacts]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching contacts: {str(e)}")


@app.delete("/api/emergency-contacts/{user_id}/{phone}")
async def delete_emergency_contact(user_id: int = Path(...), phone: str = Path(...)):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM emergency_contacts WHERE user_id = ? AND phone = ?",
                (user_id, phone)
            )
            conn.commit()

            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Contact not found")

            return {"message": "Contact deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Delete error: {str(e)}")


# Route: SOS alert (send SMS)
@app.post("/api/sos/")
async def send_sos(email: str = Form(...)):
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
            user = cursor.fetchone()

            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            print(f"User found: {email}, User ID: {user[0]}")  # Debug log

            user_id = user[0]
            cursor.execute("SELECT name, phone FROM emergency_contacts WHERE user_id = ?", (user_id,))
            contacts = cursor.fetchall()

            if not contacts:
                return {"message": "No emergency contacts found"}
            print(f"Found {len(contacts)} contacts.")  # Debug log

        alert_messages = []
        for name, phone in contacts:
            message = f"🚨 Emergency Alert: {name}, please check on the user at https://maps.app.goo.gl/gitnDezKGCz5GwyJ9 "
            sid = send_sms(phone, message)  # Send SMS using Twilio
            alert_messages.append(f"Alert sent to {name} at {phone} (SID: {sid})")

        return {
            "message": "SOS Alert triggered successfully",
            "alerts": alert_messages
        }

    except Exception as e:
        print(f"Error in SOS: {e}")  # Debug log
        raise HTTPException(status_code=500, detail=f"SOS alert error: {str(e)}")

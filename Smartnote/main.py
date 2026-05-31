import pymysql
import hashlib
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import requests

app = FastAPI()

# --- CẤU HÌNH DATABASE ---
DB_USER = "admin"
DB_PASS = "Ahihi123@"  # <-- Điền mật khẩu chính xác của bạn vào đây
DB_NAME = "smartnote"
INSTANCE_CONNECTION_NAME = "tribal-sunbeam-474413-q8:asia-east2:smartnote"

def get_db():
    try:
        return pymysql.connect(
            user=DB_USER,
            password=DB_PASS,
            database=DB_NAME,
            unix_socket=f"/cloudsql/{INSTANCE_CONNECTION_NAME}",
            cursorclass=pymysql.cursors.DictCursor
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi kết nối Database: {str(e)}")

# --- ĐỊNH NGHĨA DỮ LIỆU ---
class UserAuth(BaseModel):
    email: str
    password: str
    display_name: Optional[str] = None

class NoteCreate(BaseModel):
    user_id: int
    category_id: Optional[int] = None
    title: str
    content: Optional[str] = ""

class NoteUpdate(BaseModel):
    category_id: Optional[int] = None
    title: str
    content: Optional[str] = ""

def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

@app.get("/")
def home():
    return FileResponse("index.html")

# --- 1. API ĐĂNG KÝ ---
@app.post("/register")
def register(user: UserAuth):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            # Kiểm tra email tồn tại chưa
            cur.execute("SELECT id FROM users WHERE email = %s", (user.email,))
            if cur.fetchone():
                raise HTTPException(status_code=400, detail="Email này đã được sử dụng!")
            
            # Mã hóa mật khẩu và lưu
            hashed_pw = hash_password(user.password)
            cur.execute(
                "INSERT INTO users (email, password_hash, display_name) VALUES (%s, %s, %s)",
                (user.email, hashed_pw, user.display_name or "Người dùng ẩn danh")
            )
            conn.commit()
            return {"status": "success", "message": "Đăng ký thành công!"}
    except Exception as e:
        if isinstance(e, HTTPException): raise e
        raise HTTPException(status_code=500, detail=f"Lỗi hệ thống: {str(e)}")
    finally:
        conn.close()

# --- 2. API ĐĂNG NHẬP ---
@app.post("/login")
def login(user: UserAuth):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            hashed_pw = hash_password(user.password)
            cur.execute(
                "SELECT id, display_name FROM users WHERE email = %s AND password_hash = %s", 
                (user.email, hashed_pw)
            )
            user_data = cur.fetchone()
            if not user_data:
                raise HTTPException(status_code=401, detail="Sai email hoặc mật khẩu!")
            
            return {
                "status": "success", 
                "user_id": user_data['id'], 
                "display_name": user_data['display_name']
            }
    finally:
        conn.close()

# --- 3. API LIÊN QUAN ĐẾN GHI CHÚ VÀ THỂ LOẠI ---
@app.get("/categories")
def get_categories():
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM categories ORDER BY id ASC")
            return {"data": cur.fetchall()}
    finally:
        conn.close()

@app.get("/notes")
def get_notes(user_id: int, category_id: Optional[int] = None):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            if category_id:
                query = """SELECT n.*, c.name as category_name FROM notes n 
                           LEFT JOIN categories c ON n.category_id = c.id 
                           WHERE n.user_id = %s AND n.category_id = %s ORDER BY n.id DESC"""
                cur.execute(query, (user_id, category_id))
            else:
                query = """SELECT n.*, c.name as category_name FROM notes n 
                           LEFT JOIN categories c ON n.category_id = c.id 
                           WHERE n.user_id = %s ORDER BY n.id DESC"""
                cur.execute(query, (user_id,))
            return {"data": cur.fetchall()}
    finally:
        conn.close()

@app.post("/notes")
def create_note(note: NoteCreate):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO notes (user_id, category_id, title, content) VALUES (%s, %s, %s, %s)", 
                        (note.user_id, note.category_id, note.title, note.content))
            conn.commit()
            return {"status": "success"}
    finally:
        conn.close()

@app.put("/notes/{note_id}")
def update_note(note_id: int, note: NoteUpdate):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE notes SET category_id = %s, title = %s, content = %s WHERE id = %s",
                        (note.category_id, note.title, note.content, note_id))
            conn.commit()
            return {"status": "success"}
    finally:
        conn.close()

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
            conn.commit()
            return {"status": "success"}
    finally:
        conn.close()


    

from fastapi import HTTPException
from zoho_mail import get_zoho_messages  # Import hàm từ file mới tạo

@app.get("/sync-zoho-mail")
def sync_zoho_mail():
    mail_data = get_zoho_messages()
    
    if not mail_data:
        raise HTTPException(status_code=500, detail="Không thể lấy dữ liệu từ hệ thống Zoho Mail")
        
    return mail_data

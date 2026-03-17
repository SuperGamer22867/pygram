import flet as ft
import hashlib
import json
import os
from datetime import datetime

# ==================== БАЗА ДАННЫХ ====================
DATA_FILE = "messenger_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"users": {}, "contacts": {}, "messages": []}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ==================== ОСНОВНОЕ ПРИЛОЖЕНИЕ ====================
def main(page: ft.Page):
    page.title = "Pygram Messenger"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 20
    page.bgcolor = "#17212b"
    page.scroll = ft.ScrollMode.AUTO
    
    data = load_data()
    if "contacts" not in data:
        data["contacts"] = {}
    
    current_user = None
    chat_with = None
    
    def show_notification(msg):
        page.snack_bar = ft.SnackBar(content=ft.Text(msg))
        page.snack_bar.open = True
        page.update()
    
    # ========== ЭКРАН ВХОДА ==========
    username_input = ft.TextField(label="Имя пользователя", width=300)
    password_input = ft.TextField(label="Пароль", password=True, width=300)
    error_text = ft.Text("", color="red")
    
    def login_click(e):
        nonlocal current_user
        name = username_input.value
        pwd = password_input.value
        
        if not name or not pwd:
            error_text.value = "Заполните все поля!"
            page.update()
            return
        
        hashed = hash_password(pwd)
        
        if name in data["users"] and data["users"][name] == hashed:
            current_user = name
            if current_user not in data["contacts"]:
                data["contacts"][current_user] = []
            save_data(data)
            page.clean()
            show_chat()
        else:
            error_text.value = "Неверное имя или пароль!"
            page.update()
    
    def register_click(e):
        name = username_input.value
        pwd = password_input.value
        
        if not name or not pwd:
            error_text.value = "Заполните все поля!"
            page.update()
            return
        
        if len(pwd) < 3:
            error_text.value = "Пароль слишком короткий!"
            page.update()
            return
        
        if name in data["users"]:
            error_text.value = "Пользователь уже существует!"
            page.update()
            return
        
        data["users"][name] = hash_password(pwd)
        data["contacts"][name] = []
        save_data(data)
        error_text.value = "✅ Регистрация успешна! Теперь войдите."
        error_text.color = "green"
        page.update()
    
    def show_login():
        page.clean()
        page.add(
            ft.Column([
                ft.Text("📱 Pygram", size=48, color="blue", weight="bold"),
                ft.Text("Вход / Регистрация", size=16, color="gray"),
                ft.Divider(height=20),
                username_input,
                password_input,
                error_text,
                ft.Row([
                    ft.ElevatedButton("Войти", on_click=login_click, width=140),
                    ft.ElevatedButton("Регистрация", on_click=register_click, width=140, bgcolor="green"),
                ], alignment="center"),
            ], horizontal_alignment="center")
        )
    
    # ========== ЭКРАН ЧАТА ==========
    contacts_list = ft.Column(spacing=5, scroll="auto")
    messages_list = ft.Column(spacing=5, scroll="auto")
    msg_input = ft.TextField(hint_text="Сообщение...", expand=True)
    chat_title = ft.Text("Выберите контакт", size=18, weight="bold")
    
    def load_contacts():
        contacts_list.controls.clear()
        contacts_list.controls.append(ft.Text("📋 МОИ КОНТАКТЫ", size=14, weight="bold", color="blue"))
        
        my_contacts = data["contacts"].get(current_user, [])
        if my_contacts:
            for contact in my_contacts:
                contact_btn = ft.Container(
                    content=ft.Text(contact, size=16),
                    bgcolor="#2b3b44",
                    padding=15,
                    border_radius=5,
                    ink=True,
                    on_click=lambda e, c=contact: open_chat(c)
                )
                contacts_list.controls.append(contact_btn)
        else:
            contacts_list.controls.append(ft.Text("Нет контактов", color="gray", italic=True))
        
        contacts_list.controls.append(ft.Divider())
        contacts_list.controls.append(ft.Text("👥 ВСЕ ПОЛЬЗОВАТЕЛИ", size=14, weight="bold", color="blue"))
        
        for user in data["users"].keys():
            if user != current_user and user not in my_contacts:
                add_btn = ft.Container(
                    content=ft.Text("Добавить", color="white", size=12),
                    bgcolor="blue",
                    padding=5,
                    border_radius=5,
                    on_click=lambda e, u=user: add_contact(u)
                )
                contacts_list.controls.append(
                    ft.Row([ft.Text(user, size=16, expand=True), add_btn])
                )
        page.update()
    
    def add_contact(username):
        if username not in data["contacts"][current_user]:
            data["contacts"][current_user].append(username)
            save_data(data)
            load_contacts()
            show_notification(f"✅ {username} добавлен в контакты")
    
    def open_chat(username):
        nonlocal chat_with
        chat_with = username
        chat_title.value = f"Чат с {username}"
        load_messages()
        page.update()
    
    def load_messages():
        messages_list.controls.clear()
        if not chat_with:
            messages_list.controls.append(ft.Text("Выберите контакт", color="gray"))
            page.update()
            return
        
        chat_msgs = []
        for msg in data["messages"]:
            if (msg["from"] == current_user and msg["to"] == chat_with) or                (msg["from"] == chat_with and msg["to"] == current_user):
                chat_msgs.append(msg)
        
        if not chat_msgs:
            messages_list.controls.append(ft.Text("Нет сообщений", color="gray"))
        else:
            for msg in sorted(chat_msgs, key=lambda x: x["time"]):
                is_me = msg["from"] == current_user
                msg_bubble = ft.Container(
                    content=ft.Column([
                        ft.Text(msg["text"], color="white"),
                        ft.Text(msg["time"][11:16], size=10, color="gray", text_align="right"),
                    ]),
                    bgcolor="#2b5278" if is_me else "#2b3b44",
                    border_radius=10,
                    padding=10,
                    width=250,
                )
                messages_list.controls.append(
                    ft.Row([msg_bubble], alignment="end" if is_me else "start")
                )
        page.update()
    
    def send_message(e):
        if not chat_with or not msg_input.value:
            return
        data["messages"].append({
            "from": current_user,
            "to": chat_with,
            "text": msg_input.value,
            "time": datetime.now().isoformat()
        })
        save_data(data)
        msg_input.value = ""
        load_messages()
    
    def logout_click(e):
        nonlocal current_user, chat_with
        current_user = None
        chat_with = None
        page.clean()
        show_login()
    
    def show_chat():
        load_contacts()
        page.clean()
        page.add(
            ft.Column([
                ft.Container(
                    content=ft.Row([
                        ft.Text(f"👤 {current_user}", size=16, weight="bold", expand=True),
                        ft.ElevatedButton("Выйти", on_click=logout_click),
                    ]),
                    bgcolor="#1f2c33",
                    padding=10,
                ),
                ft.Row([
                    ft.Container(
                        content=ft.Column([
                            ft.Text("Контакты", size=16, weight="bold"),
                            ft.Divider(),
                            contacts_list,
                        ], scroll="auto"),
                        width=300,
                        bgcolor="#1f2c33",
                        padding=10,
                    ),
                    ft.Container(
                        content=ft.Column([
                            chat_title,
                            ft.Divider(),
                            ft.Container(messages_list, expand=True, padding=10),
                            ft.Row([
                                msg_input,
                                ft.Container(
                                    content=ft.Text("📤", size=20),
                                    bgcolor="blue",
                                    padding=15,
                                    border_radius=5,
                                    on_click=send_message,
                                ),
                            ]),
                        ], expand=True),
                        expand=True,
                        bgcolor="#1f2c33",
                        padding=10,
                    ),
                ], expand=True),
            ], expand=True)
        )
    
    show_login()

ft.app(target=main)

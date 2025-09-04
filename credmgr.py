import tkinter as tk
from tkinter import messagebox
import sqlite3
import subprocess

def create_user():
    username = su_username.get()
    password = su_password.get()
    user_type = su_user_type.get()

    if not username or not password:
        messagebox.showerror("Error", "Fields cannot be empty")
        return

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username, password, user_type) VALUES (?, ?, ?)",
                       (username, password, user_type))
        conn.commit()
        messagebox.showinfo("Success", "User registered")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Username already exists")
    conn.close()

def login_user():
    username = login_username.get()
    password = login_password.get()

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = cursor.fetchone()
    conn.close()

    if user:
        messagebox.showinfo("Login", f"Welcome {username}!")
        root.destroy()
        subprocess.run(["python", r"C:\Users\HP\PycharmProjects\PythonProject\GUI.py"])
    else:
        messagebox.showerror("Login Failed", "Invalid credentials")

# GUI Layout
root = tk.Tk()
root.title("Login System")

# Sign Up Frame
signup_frame = tk.LabelFrame(root, text="Sign Up")
signup_frame.pack(padx=10, pady=10)

tk.Label(signup_frame, text="Username").grid(row=0, column=0)
su_username = tk.Entry(signup_frame)
su_username.grid(row=0, column=1)

tk.Label(signup_frame, text="Password").grid(row=1, column=0)
su_password = tk.Entry(signup_frame, show="*")
su_password.grid(row=1, column=1)

tk.Label(signup_frame, text="User Type").grid(row=2, column=0)
su_user_type = tk.Entry(signup_frame)
su_user_type.insert(0, "user")
su_user_type.grid(row=2, column=1)

tk.Button(signup_frame, text="Sign Up", command=create_user).grid(row=3, columnspan=2, pady=5)

# Login Frame
login_frame = tk.LabelFrame(root, text="Login")
login_frame.pack(padx=10, pady=10)

tk.Label(login_frame, text="Username").grid(row=0, column=0)
login_username = tk.Entry(login_frame)
login_username.grid(row=0, column=1)

tk.Label(login_frame, text="Password").grid(row=1, column=0)
login_password = tk.Entry(login_frame, show="*")
login_password.grid(row=1, column=1)

tk.Button(login_frame, text="Login", command=login_user).grid(row=2, columnspan=2, pady=5)

root.mainloop()

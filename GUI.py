import sys
import torch
import torch.nn as nn
import torchvision.transforms as transforms
import torchvision.models as models
import sqlite3
from tkinter import Tk, Label, Button, filedialog, Entry, StringVar, Toplevel, messagebox
from PIL import Image, ImageTk

# ===== GLOBAL =====
current_user = None

# ===== DB INIT =====
def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "1234"))

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            image_path TEXT,
            prediction TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# ===== MODEL =====
model = models.resnet50(pretrained=False)
num_features = model.fc.in_features
model.fc = nn.Linear(num_features, 10)
model.load_state_dict(torch.load("resnet50_trained1.pth", map_location=torch.device('cpu')))
model.eval()

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# ===== MAIN APP =====
class WasteClassifierApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Waste Classification")

        Label(master, text="Select an image for classification").pack()
        self.img_label = Label(master)
        self.img_label.pack()

        Button(master, text="Classify Image", command=self.classify_image).pack()
        Button(master, text="View Classification History", command=self.show_history).pack()
        self.result_label = Label(master, text="")
        self.result_label.pack()

    def classify_image(self):
        file_path = filedialog.askopenfilename()
        if not file_path:
            return

        img = Image.open(file_path).convert("RGB")
        img_display = img.resize((300, 300))  # For GUI
        img_tk = ImageTk.PhotoImage(img_display)
        self.img_label.config(image=img_tk)
        self.img_label.image = img_tk

        img_tensor = transform(img).unsqueeze(0)

        with torch.no_grad():
            outputs = model(img_tensor)
            _, predicted = torch.max(outputs, 1)
            class_names = ["battery", "biological", "cardboard", "clothes", "glass",
                           "metal", "paper", "plastic", "shoes", "trash"]
            result = class_names[predicted.item()]

        self.result_label.config(text=f"Predicted: {result}")

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO results (username, image_path, prediction) VALUES (?, ?, ?)",
                       (current_user, file_path, result))
        conn.commit()
        conn.close()

    def show_history(self):
        history_window = Toplevel(self.master)
        history_window.title("Classification History")

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("SELECT image_path, prediction, timestamp FROM results WHERE username = ? ORDER BY timestamp DESC", (current_user,))
        rows = cursor.fetchall()
        conn.close()

        Label(history_window, text="Your Past Classifications:").pack()
        for path, pred, ts in rows:
            Label(history_window, text=f"{ts}: {pred} ({path})").pack()

# ===== LOGIN =====
class LoginWindow:
    def __init__(self, master):
        self.master = master
        self.master.title("Login")

        self.username = StringVar()
        self.password = StringVar()

        Label(master, text="Username:").pack()
        Entry(master, textvariable=self.username).pack()
        Label(master, text="Password:").pack()
        Entry(master, textvariable=self.password, show="*").pack()

        Button(master, text="Login", command=self.check_login).pack()
        Button(master, text="Sign Up", command=self.open_signup).pack()

    def check_login(self):
        user = self.username.get()
        pwd = self.password.get()

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (user, pwd))
        result = cursor.fetchone()
        conn.close()

        if result:
            global current_user
            current_user = user
            self.master.destroy()
            main_app()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    def open_signup(self):
        SignUpWindow()

# ===== SIGN UP =====
class SignUpWindow:
    def __init__(self):
        self.window = Toplevel()
        self.window.title("Sign Up")

        self.new_username = StringVar()
        self.new_password = StringVar()

        Label(self.window, text="New Username:").pack()
        Entry(self.window, textvariable=self.new_username).pack()
        Label(self.window, text="New Password:").pack()
        Entry(self.window, textvariable=self.new_password, show="*").pack()
        Button(self.window, text="Create Account", command=self.create_account).pack()

    def create_account(self):
        new_user = self.new_username.get()
        new_pass = self.new_password.get()

        if not new_user or not new_pass:
            messagebox.showwarning("Invalid Input", "Username and password cannot be empty.")
            return

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (new_user, new_pass))
            conn.commit()
            messagebox.showinfo("Success", "Account created successfully. You can now log in.")
            self.window.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists.")
        finally:
            conn.close()

# ===== MAIN FLOW =====
def main_app():
    root = Tk()
    WasteClassifierApp(root)
    root.mainloop()

if __name__ == "__main__":
    init_db()
    login_root = Tk()
    LoginWindow(login_root)
    login_root.mainloop()

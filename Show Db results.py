def show_history(self):
    history_window = Toplevel(self.master)
    history_window.title("Classification History")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT image_path, prediction, timestamp FROM results WHERE username = ? ORDER BY timestamp DESC",
                   (current_user,))
    rows = cursor.fetchall()
    conn.close()

    Label(history_window, text="Your Past Classifications:").pack()
    for path, pred, ts in rows:
        Label(history_window, text=f"{ts}: {pred} ({path})").pack()

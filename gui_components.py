# gui_components.py
import tkinter as tk
from tkinter import filedialog, messagebox


class InputWindows:

    @staticmethod
    def add_group(parent, callback):
        win = tk.Toplevel(parent)
        win.title("Yeni Qrup və Qovluq Təyini")
        win.geometry("400x220")
        win.resizable(False, False)
        win.grab_set()

        # Qrup Adı hissəsi
        tk.Label(win, text="Qrup Adı:", font=("Arial", 10, "bold")).pack(
            pady=(10, 2)
        )
        entry = tk.Entry(win, font=("Arial", 11), width=35)
        entry.pack()
        entry.focus()

        # Qovluq Seçimi hissəsi
        tk.Label(
            win, text="Paylaşılacaq Qovluğu Seçin:", font=("Arial", 10, "bold")
        ).pack(pady=(15, 2))

        path_frame = tk.Frame(win)
        path_frame.pack(fill="x", padx=20)

        path_entry = tk.Entry(path_frame, font=("Arial", 10), width=32)
        path_entry.pack(side="left", padx=(0, 5))

        def browse_folder():
            folder = filedialog.askdirectory(title="Bir qovluq seçin")
            if folder:
                path_entry.delete(0, tk.END)
                path_entry.insert(0, folder.replace("/", "\\"))

        btn_browse = tk.Button(
            path_frame, text="Seç...", command=browse_folder, bg="#e4e6eb"
        )
        btn_browse.pack(side="left")

        def save():
            g_name = entry.get().strip().replace(" ", "_")
            f_path = path_entry.get().strip()

            if not g_name:
                messagebox.showerror("Xəta", "Qrup adı boş ola bilməz!")
                return
            if not f_path:
                messagebox.showerror(
                    "Xəta", "Zəhmət olmasa bir qovluq təyin edin!"
                )
                return

            callback(g_name, f_path)
            win.destroy()

        tk.Button(
            win,
            text="Qrupu və Qovluğu Yadda Saxla",
            bg="#1877f2",
            fg="white",
            font=("Arial", 10, "bold"),
            command=save,
        ).pack(pady=25)

    @staticmethod
    def add_user(parent, group_name, existing_users_check_func, callback):
        win = tk.Toplevel(parent)
        win.title(f"{group_name} - Yeni İstifadəçi")
        win.geometry("350x220")
        win.resizable(False, False)
        win.grab_set()

        tk.Label(win, text="İstifadəçi Adı:", font=("Arial", 10, "bold")).pack(
            pady=(10, 2)
        )
        u_entry = tk.Entry(win, font=("Arial", 11), width=28)
        u_entry.pack()
        u_entry.focus()

        tk.Label(
            win,
            text="Parol (Böyük-kiçik hərf, rəqəm, simvol):",
            font=("Arial", 10, "bold"),
        ).pack(pady=(10, 2))
        p_entry = tk.Entry(win, font=("Arial", 11), width=28, show="*")
        p_entry.pack()

        def save():
            user = u_entry.get().strip().replace(" ", "_")
            pwd = p_entry.get().strip()

            if not user or not pwd:
                messagebox.showerror("Xəta", "Bütün xanaları doldurun!")
                return
            if existing_users_check_func(user):
                messagebox.showerror(
                    "Xəta", f"'{user}' adlı istifadəçi artıq siyahıda var!"
                )
                return

            callback(user, pwd)
            win.destroy()

        tk.Button(
            win,
            text="İstifadəçini Əlavə Et",
            bg="#42b72a",
            fg="white",
            command=save,
            width=20,
            font=("Arial", 10, "bold"),
        ).pack(pady=20)

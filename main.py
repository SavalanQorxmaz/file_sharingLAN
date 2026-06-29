# main.py
import ctypes
import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk
import webbrowser

# Öz komponentlərimizi daxil edirik
import sys_ops
from gui_components import InputWindows


def is_admin():
    """İnzibatçı səlahiyyətlərini yoxlayır"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except:
        return False


def elevate_privileges():
    """Proqramı avtomatik olaraq Administrator statusu ilə yenidən başladır"""
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, " ".join(sys.argv), None, 1
        )
        sys.exit(0)


# Avtomatik inzibatçı icazəsi tələbi
elevate_privileges()


class MainApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Windows Local Manager & Graph Monitor")
        self.root.geometry("800x650")
        self.root.configure(bg="#f0f2f5")
        self.root.state('zoomed')

        # Yeni Struktur: { "Qrup_Adi": {"folder": "Yol", "users": [...] } }
        self.groups_data = {}
        self.setup_ui()
        self.refresh_system_tree()

    def open_linkedin(self):
        """LinkedIn profilini standart brauzerdə açır"""
        webbrowser.open("https://linkedin.com")

    def show_about_dialog(self):
        """Məlumat ikonuna basdıqda açılan Popup mühiti"""
        about_window = tk.Toplevel(self.root)
        about_window.title("About / Haqqında")
        about_window.geometry("380x260")
        about_window.configure(bg="white")
        about_window.resizable(False, False)
        about_window.transient(self.root)
        about_window.grab_set()

        about_window.update_idletasks()
        width = about_window.winfo_width()
        height = about_window.winfo_height()
        x = (about_window.winfo_screenwidth() // 2) - (width // 2)
        y = (about_window.winfo_screenheight() // 2) - (height // 2)
        about_window.geometry(f'{width}x{height}+{x}+{y}')

        tk.Label(
            about_window,
            text="🚀 Windows Group & User Orchestrator",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#252627"
        ).pack(pady=(20, 5))

        tk.Label(
            about_window,
            text="Versiya: 1.0.0 (2026)\n\n"
                 "Bu layihə Savalan Qorxmaz tərəfindən\n"
                 "idarə olunaraq, AI Collaborator (Google)\n"
                 "köməkliyinin ortaq mühəndisliyi ilə yaradılmışdır.",
            font=("Arial", 10),
            bg="white",
            justify="center",
            fg="#555555"
        ).pack(pady=10)

        linkedin_btn = tk.Button(
            about_window,
            text="🌐 Savalan Qorxmaz | LinkedIn",
            bg="#0077B5",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
            command=self.open_linkedin
        )
        linkedin_btn.pack(pady=15)

    def setup_ui(self):
                # 1. Üst Başlıq (Yenilənmiş variant)
        header = tk.Frame(self.root, bg="#f0f2f5", height=50)
        header.pack(fill="x")
        
        tk.Label(
            header,
            text="👥 Windows Group & User Orchestrator",
            fg="black",
            bg="#f0f2f5",
            font=("Arial", 14, "bold"),
        ).pack(side="left", padx=20, pady=10)

        # ℹ️ İnfo İkonu Düyməsi - İndi Header-in sağ küncündədir
        about_icon_btn = tk.Button(
            header,
            text="ℹ️",
            bg="#f0f2f5",
            fg="#1877f2",
            font=("Arial", 14, "bold"),
            bd=0,
            activebackground="#f0f2f5",
            cursor="hand2",
            command=self.show_about_dialog
        )
        about_icon_btn.pack(side="right", padx=20, pady=10)


        # 2. Əsas Konteyner (PanedWindow yerinə adi Frame istifadə edirik)
        main_container = tk.Frame(self.root, bg="#f0f2f5")
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # ---- SOL PANEL (Ekranın tam 70%-ni tutur: relwidth=0.7) ----
        left_frame = tk.Frame(main_container, bg="#f0f2f5")
        left_frame.place(relx=0.0, rely=0.0, relwidth=0.7, relheight=1.0)

        # Sol Panel Üst Hissə
        ctrl_frame = tk.Frame(left_frame, bg="#f0f2f5")
        ctrl_frame.pack(fill="x", side="top", pady=5)
        tk.Button(
            ctrl_frame,
            text="➕ Yeni Qrup və Qovluq Əlavə Et",
            bg="#252627",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.trigger_add_group,
            relief="flat",
            cursor="hand2"
        ).pack(side="left")

                # Sol Panel Alt Hissə
        apply_footer = tk.Frame(left_frame, bg="#f0f2f5")
        apply_footer.pack(fill="x", side='bottom', pady=5)
        
        apply_btn = tk.Button(
            apply_footer,
            text="🚀 Siyahını Windows-da Real Olaraq Yaradın",
            bg="#1877f2",
            fg="white",
            font=("Arial", 11, "bold"),
            command=self.execute_provisioning,
            relief="flat",
            pady=8,
            cursor="hand2"
        )
        apply_btn.pack(fill="x", side="top", padx=10, pady=5)


        # Sol Panel Orta Hissə (Middle Frame - Ağıllı Scroll ilə)
        middle_frame = tk.Frame(left_frame, bg="#f0f2f5")
        middle_frame.pack(fill="both", expand=True, pady=5)
        
        canvas = tk.Canvas(middle_frame, bg="#f0f2f5", highlightthickness=0)
        scrollbar = ttk.Scrollbar(middle_frame, orient="vertical", command=canvas.yview)
        
        self.scrollable_frame = tk.Frame(canvas, bg="#f0f2f5")
        
        def toggle_scrollbar(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            if self.scrollable_frame.winfo_reqheight() > canvas.winfo_height():
                canvas.configure(yscrollcommand=scrollbar.set)
                scrollbar.pack(side="right", fill="y")
            else:
                canvas.configure(yscrollcommand="")
                scrollbar.pack_forget()

        self.scrollable_frame.bind("<Configure>", toggle_scrollbar)
        canvas.bind("<Configure>", lambda e: [canvas.itemconfig(canvas_window, width=e.width), toggle_scrollbar()])
        
        canvas_window = canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.pack(side="left", fill="both", expand=True)


        # ---- SAĞ PANEL (Ekranın qalan 30%-ni tutur: relwidth=0.3, boşluq üçün relx=0.705) ----
        # Arada incə boşluq (border effekti) qalması üçün relx=0.705 və relwidth=0.295 etdik
        right_frame = tk.LabelFrame(
            main_container,
            text=" 📊 Sistemdə Mövcud Olan Qrup və İstifadəçilər ",
            font=("Arial", 10, "bold"),
            bg="white",
            padx=10,
            pady=10,
        )
        right_frame.place(relx=0.705, rely=0.0, relwidth=0.295, relheight=1.0)

        self.tree = ttk.Treeview(right_frame, columns=("Type"), displaycolumns=())
        self.tree.heading("#0", text="Qruplar / İstifadəçilər", anchor="w")

        tree_scroll = ttk.Scrollbar(
            right_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=tree_scroll.set)

        self.tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

        self.refresh_left_ui()


    def refresh_system_tree(self):
        """Sistemdəki real məlumatları oxuyub sağ tərəfdə ağac formasına salır"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        current_system_data = sys_ops.get_system_groups_and_users()

        for group, users in current_system_data.items():
            g_node = self.tree.insert("", "end", text=f"📂 {group}", open=False)
            for user in users:
                self.tree.insert(g_node, "end", text=f"👤 {user}")

    def refresh_left_ui(self):
        """Sol tərəfdəki yaradılacaqlar pəncərəsini yeniləyir"""
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        if not self.groups_data:
            tk.Label(
                self.scrollable_frame,
                text="Yaradılacaq siyahı boşdur. Yuxarıdakı düymədən qrup və qovluq təyin edin.",
                bg="#f0f2f5",
                font=("Arial", 10, "italic"),
            ).pack(pady=30)
            return

        for group_name, info in self.groups_data.items():
            folder_path = info["folder"]
            users = info["users"]

            card = tk.LabelFrame(
                self.scrollable_frame,
                text=f" Qrup: {group_name} ",
                bg="white",
                font=("Arial", 10, "bold"),
                padx=10,
                pady=5,
            )
            card.pack(fill="x", pady=8, padx=5)

            # Dinamik təyin edilən qovluğun adını kartın daxilində göstəririk
            lbl_path = tk.Label(
                card,
                text=f"📁 Yol: {folder_path}",
                font=("Arial", 9, "italic"),
                fg="#65676b",
                bg="white",
            )
            lbl_path.pack(side="top", anchor="w", pady=(0, 5))

            tk.Button(
                card,
                text="➕ İstifadəçi",
                bg="#e4e6eb",
                bd=0,
                command=lambda g=group_name: self.trigger_add_user(g),
            ).pack(anchor="ne")

            for idx, u_info in enumerate(users):
                u_frame = tk.Frame(card, bg="#f7f8fa")
                u_frame.pack(fill="x", pady=2)
                tk.Label(
                    u_frame,
                    text=f"👤 {u_info['user']}  |  🔑 {'*' * len(u_info['pass'])}",
                    bg="#f7f8fa",
                ).pack(side="left", padx=5)
                tk.Button(
                    u_frame,
                    text="❌",
                    bg="#f7f8fa",
                    fg="red",
                    bd=0,
                    command=lambda g=group_name, i=idx: self.delete_user(g, i),
                ).pack(side="right")

    def trigger_add_group(self):
        InputWindows.add_group(self.root, self.callback_add_group)

    def callback_add_group(self, g_name, f_path):
        if g_name in self.groups_data:
            messagebox.showwarning("Xəbərdarlıq", "Bu qrup artıq siyahıda var!")
            return
        self.groups_data[g_name] = {"folder": f_path, "users": []}
        self.refresh_left_ui()
        # Məzmun dəyişdikdən sonra scroll-u yenidən hesabla
        self.root.update_idletasks()

    def trigger_add_user(self, group_name):
        InputWindows.add_user(
            self.root,
            group_name,
            self.check_user_exists,
            lambda u, p: self.callback_add_user(group_name, u, p),
        )

    def check_user_exists(self, username):
        for g, info in self.groups_data.items():
            if any(u["user"].lower() == username.lower() for u in info["users"]):
                return True
        return False

    def callback_add_user(self, group_name, username, password):
        self.groups_data[group_name]["users"].append(
            {"user": username, "pass": password}
        )
        self.refresh_left_ui()
        # İstifadəçi əlavə ediləndə ekran uzana bilər, scroll-u yeniləyirik
        self.root.update_idletasks()

    def delete_user(self, group_name, index):
        del self.groups_data[group_name]["users"][index]
        self.refresh_left_ui()       
        # İstifadəçi silinəndə ekran qısala bilər, scroll-u yeniləyirik
        self.root.update_idletasks()

    def execute_provisioning(self):
        if not self.groups_data:
            messagebox.showwarning(
                "Boş siyahı", "Yaradılacaq qrup və ya qovluq təyin edilməyib!"
            )
            return

        if messagebox.askyesno("Təsdiq", "Dəyişikliklər sistemə tətbiq edilsin?"):
            logs = sys_ops.provision_windows_structure(self.groups_data)
            messagebox.showinfo(
                "Uğurlu", "Əməliyyat icra edildi. Sistem qrafı yenilənir."
            )
            
            # 🔁 EN VACIB HISSE: Proses bitən kimi sağ tərəfi dərhal canlı olaraq yeniləyirik
            self.refresh_system_tree()

            # Sol tərəfdəki müvəqqəti siyahını sıfırlayırıq
            self.groups_data.clear()
            self.refresh_left_ui()

            self.root.update_idletasks()  # Siyahı sıfırlananda scrollbar-ı tamamilə itirir

            # Jurnal pəncərəsi
            log_win = tk.Toplevel(self.root)
            log_win.title("Log")
            txt = tk.Text(log_win, font=("Consolas", 10))
            txt.pack(fill="both", expand=True, padx=5, pady=5)
            txt.insert("1.0", "\n".join(logs))
            txt.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()

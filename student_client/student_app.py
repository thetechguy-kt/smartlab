import tkinter as tk
import socketio
import threading
import requests
import platform
import os
from datetime import datetime

SERVER_URL = "http://192.168.88.141:8081"


class StudentApp:

    def __init__(self):

        self.grno = None
        self.name = None
        self.pc_name = platform.node()
        self.login_time = None

        self.frozen = False
        self.freeze_window = None

        self.sio = socketio.Client()

        self.root = tk.Tk()
        self.root.title("SmartLab Student Client")
        self.root.geometry("540x440")
        self.root.configure(bg="#0b1220")

        self.build_login()
        self.root.mainloop()

    # ================= UI HELPERS ================= #

    def modern_button(self, parent, text, bg, fg, cmd):

        btn = tk.Label(
            parent,
            text=text,
            bg=bg,
            fg=fg,
            font=("Segoe UI", 12, "bold"),
            padx=20,
            pady=10,
            cursor="hand2"
        )

        def on_enter(e):
            btn.config(bg="#111827")

        def on_leave(e):
            btn.config(bg=bg)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        btn.bind("<Button-1>", lambda e: cmd())

        return btn

    # ================= LOGIN ================= #

    def build_login(self):

        for w in self.root.winfo_children():
            w.destroy()

        container = tk.Frame(self.root, bg="#0b1220")
        container.pack(expand=True)

        tk.Label(
            container,
            text="SmartLab Student Login",
            bg="#0b1220",
            fg="#38bdf8",
            font=("Segoe UI", 20, "bold")
        ).pack(pady=20)

        tk.Label(container, text="GR Number", bg="#0b1220", fg="#94a3b8",
                 font=("Segoe UI", 11)).pack()

        self.gr_entry = tk.Entry(
            container,
            font=("Segoe UI", 14),
            width=28,
            bg="#1e293b",
            fg="white",
            insertbackground="white",
            relief="flat"
        )
        self.gr_entry.pack(pady=5)

        tk.Label(container, text="Password", bg="#0b1220", fg="#94a3b8",
                 font=("Segoe UI", 11)).pack()

        self.pass_entry = tk.Entry(
            container,
            font=("Segoe UI", 14),
            width=28,
            bg="#1e293b",
            fg="white",
            insertbackground="white",
            relief="flat",
            show="*"
        )
        self.pass_entry.pack(pady=5)

        # ERROR LABEL (BIGGER + CLEAR)
        self.msg = tk.Label(
            container,
            text="",
            bg="#0b1220",
            fg="#f87171",
            font=("Segoe UI", 13, "bold")
        )
        self.msg.pack(pady=10)

        login_btn = self.modern_button(
            container,
            "LOGIN",
            "#2563eb",
            "white",
            self.login
        )
        login_btn.pack(pady=15)

    # ================= LOGIN LOGIC ================= #

    def login(self):

        try:

            r = requests.post(
                f"{SERVER_URL}/student_login",
                json={
                    "grno": self.gr_entry.get(),
                    "password": self.pass_entry.get()
                }
            )

            data = r.json()

        except:

            self.show_error("Server Offline")
            return

        # INVALID GR
        if data["status"] == "invalid_grno":
            self.show_error("Invalid GR Number")
            return

        # WRONG PASSWORD
        if data["status"] == "wrong_password":
            self.show_error("Wrong Password")
            return

        # MULTI LOGIN BLOCK
        if data["status"] == "already_logged_in":
            self.show_error("Already Logged In Elsewhere")
            return

        if data["status"] != "success":
            self.show_error("Login Failed")
            return

        self.grno = self.gr_entry.get()
        self.name = data["name"]
        self.login_time = str(datetime.now())

        threading.Thread(
            target=self.start_socket,
            daemon=True
        ).start()

        self.show_dashboard()

        # ================= SOCKET ================= #

    def start_socket(self):

            @self.sio.on("command")
            def handle_command(data):

                cmd = data.get("command")
                print("COMMAND:", cmd)

                if cmd == "shutdown":
                    os.system("shutdown /s /t 1")

                elif cmd == "restart":
                    os.system("shutdown /r /t 1")

                elif cmd == "lock":
                    os.system("rundll32.exe user32.dll,LockWorkStation")

                elif cmd == "freeze":
                    self.freeze_screen()

                elif cmd == "unfreeze":
                    self.unfreeze_screen()

            self.sio.connect(SERVER_URL)

            self.sio.emit("connect_student", {
                "grno": self.grno,
                "student_name": self.name,
                "pc_name": self.pc_name
            })

            self.sio.wait()

    # ================= DASHBOARD ================= #

    def show_dashboard(self):

        for w in self.root.winfo_children():
            w.destroy()

        main = tk.Frame(self.root, bg="#0b1220")
        main.pack(expand=True)

        tk.Label(
            main,
            text=f"Welcome {self.name}",
            bg="#0b1220",
            fg="#38bdf8",
            font=("Segoe UI", 18, "bold")
        ).pack(pady=10)

        info_box = tk.Frame(main, bg="#111827", padx=20, pady=15)
        info_box.pack(pady=10)

        tk.Label(info_box, text=f"GR: {self.grno}",
                 bg="#111827", fg="white", font=("Segoe UI", 12)).pack(anchor="w")

        tk.Label(info_box, text=f"PC: {self.pc_name}",
                 bg="#111827", fg="white", font=("Segoe UI", 12)).pack(anchor="w")

        tk.Label(info_box, text=f"Login: {self.login_time}",
                 bg="#111827", fg="white", font=("Segoe UI", 12)).pack(anchor="w")

        logout_btn = self.modern_button(
            main,
            "LOGOUT",
            "#ef4444",
            "white",
            self.logout
        )
        logout_btn.pack(pady=20)
        
    def show_error(self, message):

        self.msg.config(text=message)

    # ================= LOGOUT ================= #

    def logout(self):

        try:
            requests.post(f"{SERVER_URL}/student_logout",
                          json={"grno": self.grno})
        except:
            pass

        try:
            self.sio.disconnect()
        except:
            pass

        self.root.destroy()

    # ================= FREEZE ================= #

    def freeze_screen(self):

        if self.frozen:
            return

        self.frozen = True

        self.freeze_window = tk.Toplevel(self.root)
        self.freeze_window.attributes("-fullscreen", True)
        self.freeze_window.attributes("-topmost", True)
        self.freeze_window.configure(bg="#000000")

        tk.Label(
            self.freeze_window,
            text="Screen Frozen By Teacher!",
            fg="#ef4444",
            bg="#000000",
            font=("Segoe UI", 40, "bold")
        ).pack(expand=True)

        self.freeze_window.bind("<Alt-F4>", lambda e: "break")
        self.freeze_window.protocol("WM_DELETE_WINDOW", lambda: None)

    def unfreeze_screen(self):

        self.frozen = False

        if self.freeze_window:
            self.freeze_window.destroy()
            self.freeze_window = None


if __name__ == "__main__":
    StudentApp()
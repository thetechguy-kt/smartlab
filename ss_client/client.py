# ============================================
# SmartLab Student Space Client
# ============================================

import os
import ctypes
import customtkinter as ctk
from tkinter import messagebox

from mapper import (
    connect_drive,
    disconnect_drive,
    is_connected,
    get_connected_student
)

from storage import (
    get_storage_info
)

from config import (
    SERVER_IP,
    SHARE_NAME,
    DRIVE_LETTER,
    TOTAL_QUOTA_GB
)


# ============================================
# Theme
# ============================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# ============================================
# Main Window
# ============================================

class StudentSpaceApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("SmartLab Student Space")

        self.geometry("700x560")

        self.resizable(False, False)

        self.protocol(
            "WM_DELETE_WINDOW",
            self.on_close
        )

        # Current student
        self.student_id = ""

        # Connected?
        self.connected = False

        # Build UI
        self.create_widgets()

        # Detect connection
        self.check_existing_connection()


# ============================================
# Widgets
# ============================================

    def create_widgets(self):

        ##################################################
        # Title
        ##################################################

        self.lbl_title = ctk.CTkLabel(
            self,
            text="SmartLab Student Space",
            font=("Segoe UI", 28, "bold")
        )

        self.lbl_title.pack(
            pady=(25,10)
        )

        ##################################################
        # Login Frame
        ##################################################

        self.login_frame = ctk.CTkFrame(
            self,
            width=620,
            height=180,
            corner_radius=15
        )

        self.login_frame.pack(
            padx=20,
            pady=10,
            fill="x"
        )

        ##################################################
        # Student ID
        ##################################################

        self.lbl_student = ctk.CTkLabel(
            self.login_frame,
            text="Student ID",
            font=("Segoe UI",15)
        )

        self.lbl_student.place(
            x=30,
            y=25
        )

        self.entry_student = ctk.CTkEntry(
            self.login_frame,
            width=250,
            height=38,
            placeholder_text="Enter GR Number"
        )

        self.entry_student.place(
            x=30,
            y=55
        )

        ##################################################
        # Password
        ##################################################

        self.lbl_password = ctk.CTkLabel(
            self.login_frame,
            text="Shared Drive Password",
            font=("Segoe UI",15)
        )

        self.lbl_password.place(
            x=330,
            y=25
        )

        self.entry_password = ctk.CTkEntry(
            self.login_frame,
            width=250,
            height=38,
            show="*",
            placeholder_text="Password"
        )

        self.entry_password.place(
            x=330,
            y=55
        )

        ##################################################
        # Connect Button
        ##################################################

        self.btn_connect = ctk.CTkButton(
            self.login_frame,
            text="Connect",
            width=180,
            height=42,
            command=self.toggle_connection
        )

        self.btn_connect.place(
            relx=0.5,
            y=125,
            anchor="center"
        )

        ##################################################
        # Status
        ##################################################

        self.lbl_status = ctk.CTkLabel(
            self,
            text="Status : Disconnected",
            text_color="red",
            font=("Segoe UI",15,"bold")
        )

        self.lbl_status.pack(
            pady=(10,5)
        )

        ##################################################
        # Storage Frame
        ##################################################

        self.storage_frame = ctk.CTkFrame(
            self,
            width=620,
            height=230,
            corner_radius=15
        )

        self.storage_frame.pack(
            padx=20,
            pady=10,
            fill="x"
        )

        ##################################################
        # Heading
        ##################################################

        self.lbl_storage = ctk.CTkLabel(
            self.storage_frame,
            text="Storage Usage",
            font=("Segoe UI",22,"bold")
        )

        self.lbl_storage.pack(
            pady=(20,10)
        )

        ##################################################
        # Student Name
        ##################################################

        self.lbl_student_info = ctk.CTkLabel(
            self.storage_frame,
            text="Student : -",
            font=("Segoe UI",16)
        )

        self.lbl_student_info.pack()

        ##################################################
        # Drive
        ##################################################

        self.lbl_drive = ctk.CTkLabel(
            self.storage_frame,
            text=f"Drive : {DRIVE_LETTER}",
            font=("Segoe UI",16)
        )

        self.lbl_drive.pack(
            pady=4
        )

        ##################################################
        # Used
        ##################################################

        self.lbl_used = ctk.CTkLabel(
            self.storage_frame,
            text=f"Used : 0.00 GB / {TOTAL_QUOTA_GB} GB",
            font=("Segoe UI",16)
        )

        self.lbl_used.pack()

        ##################################################
        # Free
        ##################################################

        self.lbl_free = ctk.CTkLabel(
            self.storage_frame,
            text=f"Free : {TOTAL_QUOTA_GB:.2f} GB",
            font=("Segoe UI",16)
        )

        self.lbl_free.pack(
            pady=4
        )

        ##################################################
        # Progress Bar
        ##################################################

        self.progress = ctk.CTkProgressBar(
            self.storage_frame,
            width=500,
            height=22
        )

        self.progress.pack(
            pady=18
        )

        self.progress.set(0)

        ##################################################
        # Refresh
        ##################################################

        self.btn_refresh = ctk.CTkButton(
            self.storage_frame,
            text="Refresh Usage",
            width=170,
            command=self.refresh_storage
        )

        self.btn_refresh.pack(
            pady=(5,15)
        )
    # ============================================
    # Connection Logic
    # ============================================

    def toggle_connection(self):

        if self.connected:
            self.disconnect()
        else:
            self.connect()

    # ----------------------------------------

    def connect(self):

        student = self.entry_student.get().strip()
        password = self.entry_password.get().strip()

        if student == "":
            messagebox.showwarning(
                "Student ID",
                "Please enter your Student ID."
            )
            return

        if password == "":
            messagebox.showwarning(
                "Password",
                "Please enter your shared drive password."
            )
            return

        success, message = connect_drive(
            student,
            password
        )

        if not success:
            messagebox.showerror(
                "Connection Failed",
                message
            )
            return

        self.student_id = student
        self.connected = True

        self.lbl_status.configure(
            text="Status : Connected",
            text_color="lime"
        )

        self.btn_connect.configure(
            text="Disconnect"
        )

        self.entry_student.configure(
            state="disabled"
        )

        self.entry_password.configure(
            state="disabled"
        )

        self.lbl_student_info.configure(
            text=f"Student : {student}"
        )

        try:
            os.startfile(f"{DRIVE_LETTER}\\")
        except Exception:
            pass

        self.refresh_storage()

    # ----------------------------------------

    def disconnect(self):

        disconnect_drive()

        self.connected = False
        self.student_id = ""

        self.lbl_status.configure(
            text="Status : Disconnected",
            text_color="red"
        )

        self.btn_connect.configure(
            text="Connect"
        )

        self.entry_student.configure(
            state="normal"
        )

        self.entry_password.configure(
            state="normal"
        )

        self.entry_password.delete(
            0,
            "end"
        )

        self.lbl_student_info.configure(
            text="Student : -"
        )

        self.lbl_used.configure(
            text=f"Used : 0.00 GB / {TOTAL_QUOTA_GB} GB"
        )

        self.lbl_free.configure(
            text=f"Free : {TOTAL_QUOTA_GB:.2f} GB"
        )

        self.progress.set(0)

    # ----------------------------------------

    def check_existing_connection(self):

        if not is_connected():
            return

        self.connected = True

        self.lbl_status.configure(
            text="Status : Connected",
            text_color="lime"
        )

        self.btn_connect.configure(
            text="Disconnect"
        )

        self.entry_student.configure(
            state="disabled"
        )

        self.entry_password.configure(
            state="disabled"
        )

        self.refresh_storage()

    # ----------------------------------------

    def on_close(self):

        self.destroy()
    # ============================================
# Storage / Refresh
# client.py (Part 3)
# ============================================

    def refresh_storage(self):

        if not self.connected:
            return

        try:

            info = get_storage_info(self.student_id)

            used = info["used_gb"]
            free = info["free_gb"]
            total = info["total_gb"]

            percent = info["percent"]

            self.lbl_used.configure(
                text=f"Used : {used:.2f} GB / {total:.2f} GB"
            )

            self.lbl_free.configure(
                text=f"Free : {free:.2f} GB"
            )

            self.progress.set(
                percent / 100
            )

        except Exception as e:

            messagebox.showerror(
                "Storage Error",
                str(e)
            )

    # ----------------------------------------

    def reset_storage_display(self):

        self.lbl_student_info.configure(
            text="Student : -"
        )

        self.lbl_used.configure(
            text=f"Used : 0.00 GB / {TOTAL_QUOTA_GB:.2f} GB"
        )

        self.lbl_free.configure(
            text=f"Free : {TOTAL_QUOTA_GB:.2f} GB"
        )

        self.progress.set(0)


# ============================================
# Main
# ============================================

if __name__ == "__main__":

    try:

        ctypes.windll.shcore.SetProcessDpiAwareness(1)

    except:

        pass

    app = StudentSpaceApp()

    app.mainloop()
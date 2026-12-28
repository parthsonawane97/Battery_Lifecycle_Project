import customtkinter as ctk
from tkinter import messagebox
from database import get_connection
from audit import log_audit


class LoginPage:

    def __init__(self, root, on_login_success):

        self.root = root
        self.on_login_success = on_login_success

        self.root.title(
            "EV Battery Asset Management System"
        )

        self.root.geometry(
            "500x600"
        )

        self.root.resizable(
            False,
            False
        )

        self.create_login_screen()

    # =====================================================
    # LOGIN SCREEN
    # =====================================================

    def create_login_screen(self):

        self.main_frame = ctk.CTkFrame(
            self.root,
            fg_color="#F4F7FB"
        )

        self.main_frame.pack(
            fill="both",
            expand=True
        )

        ctk.CTkLabel(
            self.main_frame,
            text="🔋",
            font=("Segoe UI", 55)
        ).pack(
            pady=(45, 5)
        )

        ctk.CTkLabel(
            self.main_frame,
            text="Battery Asset Management",
            font=("Segoe UI", 25, "bold"),
            text_color="#10233F"
        ).pack()

        ctk.CTkLabel(
            self.main_frame,
            text="EV Battery Lifecycle Management System",
            font=("Segoe UI", 12),
            text_color="#64748B"
        ).pack(
            pady=(5, 30)
        )

        card = ctk.CTkFrame(
            self.main_frame,
            fg_color="white",
            corner_radius=15
        )

        card.pack(
            padx=50,
            fill="x"
        )

        ctk.CTkLabel(
            card,
            text="Username",
            font=("Segoe UI", 13, "bold")
        ).pack(
            anchor="w",
            padx=35,
            pady=(30, 5)
        )

        self.username_entry = ctk.CTkEntry(
            card,
            placeholder_text="Enter username",
            height=40
        )

        self.username_entry.pack(
            fill="x",
            padx=35
        )

        ctk.CTkLabel(
            card,
            text="Password",
            font=("Segoe UI", 13, "bold")
        ).pack(
            anchor="w",
            padx=35,
            pady=(15, 5)
        )

        self.password_entry = ctk.CTkEntry(
            card,
            placeholder_text="Enter password",
            show="●",
            height=40
        )

        self.password_entry.pack(
            fill="x",
            padx=35
        )

        ctk.CTkButton(
            card,
            text="🔐  LOGIN",
            height=42,
            font=("Segoe UI", 13, "bold"),
            command=self.login
        ).pack(
            fill="x",
            padx=35,
            pady=(25, 30)
        )

        self.password_entry.bind(
            "<Return>",
            lambda event: self.login()
        )

    # =====================================================
    # LOGIN
    # =====================================================

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:

            messagebox.showwarning(
                "Login Required",
                "Enter username and password."
            )

            return

        try:

            db = get_connection()

            cursor = db.cursor(
                dictionary=True
            )

            cursor.execute("""
                SELECT
                    User_ID,
                    Username,
                    Full_Name,
                    Role,
                    Status
                FROM System_User
                WHERE Username = %s
                AND Password_Hash = %s
                AND Status = 'Active'
            """, (username, password))

            user = cursor.fetchone()

            cursor.close()
            db.close()

            if user:

                # Audit login

                log_audit(
                    user["User_ID"],
                    user["Username"],
                    "LOGIN",
                    "System_User",
                    user["User_ID"],
                    "User logged into the system"
                )

                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome {user['Full_Name']}!\n\n"
                    f"Role: {user['Role']}"
                )

                self.main_frame.destroy()

                self.on_login_success(user)

            else:

                messagebox.showerror(
                    "Login Failed",
                    "Invalid username or password."
                )

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )
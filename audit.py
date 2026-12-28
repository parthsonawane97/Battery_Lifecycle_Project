import customtkinter as ctk
from tkinter import messagebox
from database import get_connection


# =========================================================
# AUDIT LOG FUNCTION
# =========================================================

def log_audit(
    user_id,
    username,
    action_type,
    table_name,
    record_id,
    description
):

    try:

        db = get_connection()
        cursor = db.cursor()

        query = """
            INSERT INTO Audit_Log
            (
                User_ID,
                Username,
                Action_Type,
                Table_Name,
                Record_ID,
                Description
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                user_id,
                username,
                action_type,
                table_name,
                record_id,
                description
            )
        )

        db.commit()

        cursor.close()
        db.close()

        return True

    except Exception as e:

        print("Audit Log Error:", e)
        return False


# =========================================================
# AUDIT LOG PAGE
# =========================================================

class AuditPage(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color="#F4F7FB"
        )

        self.create_ui()
        self.load_logs()

    # =====================================================
    # UI
    # =====================================================

    def create_ui(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=25,
            pady=(20, 10)
        )

        ctk.CTkLabel(
            header,
            text="📝 Audit Log",
            font=("Segoe UI", 26, "bold"),
            text_color="#10233F"
        ).pack(
            side="left"
        )

        ctk.CTkButton(
            header,
            text="🔄 Refresh",
            width=110,
            command=self.load_logs
        ).pack(
            side="right"
        )

        ctk.CTkLabel(
            self,
            text="Track important actions performed in the Battery Management System",
            font=("Segoe UI", 13),
            text_color="#64748B"
        ).pack(
            anchor="w",
            padx=27
        )

        # Table

        self.table_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="white",
            corner_radius=12
        )

        self.table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

    # =====================================================
    # LOAD LOGS
    # =====================================================

    def load_logs(self):

        for widget in self.table_frame.winfo_children():
            widget.destroy()

        try:

            db = get_connection()
            cursor = db.cursor()

            cursor.execute("""
                SELECT
                    Audit_ID,
                    Username,
                    Action_Type,
                    Table_Name,
                    Record_ID,
                    Description,
                    Action_Time
                FROM Audit_Log
                ORDER BY Action_Time DESC
                LIMIT 200
            """)

            logs = cursor.fetchall()

            cursor.close()
            db.close()

            headers = [
                "ID",
                "User",
                "Action",
                "Table",
                "Record",
                "Description",
                "Time"
            ]

            for col, header in enumerate(headers):

                ctk.CTkLabel(
                    self.table_frame,
                    text=header,
                    font=("Segoe UI", 12, "bold"),
                    text_color="#1E293B"
                ).grid(
                    row=0,
                    column=col,
                    padx=10,
                    pady=10,
                    sticky="w"
                )

            for row, log in enumerate(logs, start=1):

                values = [
                    log["Audit_ID"],
                    log["Username"],
                    log["Action_Type"],
                    log["Table_Name"],
                    log["Record_ID"],
                    log["Description"],
                    str(log["Action_Time"])
                ]

                for col, value in enumerate(values):

                    ctk.CTkLabel(
                        self.table_frame,
                        text=str(value),
                        font=("Segoe UI", 11),
                        text_color="#334155"
                    ).grid(
                        row=row,
                        column=col,
                        padx=10,
                        pady=7,
                        sticky="w"
                    )

        except Exception as e:

            messagebox.showerror(
                "Audit Log Error",
                str(e)
            )

import customtkinter as ctk
from tkinter import messagebox
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from database import get_connection


class MaintenancePage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F4F7FB")

        self.build_ui()
        self.load_records()

    # =====================================================
    # UI
    # =====================================================

    def build_ui(self):

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=25, pady=20)

        title_area = ctk.CTkFrame(header, fg_color="transparent")
        title_area.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            title_area,
            text="Maintenance Management",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#172033"
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_area,
            text="Track battery maintenance activities, service costs and status",
            font=ctk.CTkFont(size=14),
            text_color="#6B7280"
        ).pack(anchor="w")

        button_area = ctk.CTkFrame(header, fg_color="transparent")
        button_area.pack(side="right", padx=(10, 0))

        ctk.CTkButton(
            button_area,
            text="Refresh",
            width=90,
            height=40,
            fg_color="#64748B",
            hover_color="#475569",
            command=self.load_records
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            button_area,
            text="+ Add Maintenance",
            width=155,
            height=40,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.add_maintenance
        ).pack(side="left", padx=5)

        self.summary_label = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=13),
            text_color="#475569"
        )
        self.summary_label.pack(anchor="w", padx=30, pady=(0, 10))

        self.table = ctk.CTkScrollableFrame(
            self,
            fg_color="white",
            corner_radius=15
        )
        self.table.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 20)
        )

    # =====================================================
    # DATABASE
    # =====================================================

    def load_records(self):

        for widget in self.table.winfo_children():
            widget.destroy()

        db = None

        try:
            db = get_connection()

            with db.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        m.maintenance_id,
                        m.battery_id,
                        b.battery_model,
                        m.maintenance_date,
                        m.issue_description,
                        m.action_taken,
                        m.technician_name,
                        m.cost,
                        m.status
                    FROM maintenance AS m
                    JOIN battery AS b
                        ON m.battery_id = b.battery_id
                    ORDER BY
                        m.maintenance_date DESC,
                        m.maintenance_id DESC
                """)

                records = cursor.fetchall()

            headers = [
                "ID",
                "BATTERY",
                "MODEL",
                "DATE",
                "ISSUE",
                "ACTION TAKEN",
                "TECHNICIAN",
                "COST",
                "STATUS"
            ]

            for col, heading in enumerate(headers):
                ctk.CTkLabel(
                    self.table,
                    text=heading,
                    font=ctk.CTkFont(size=12, weight="bold"),
                    text_color="#475569"
                ).grid(
                    row=0,
                    column=col,
                    padx=10,
                    pady=12,
                    sticky="w"
                )

            for row_index, item in enumerate(records, start=1):

                cost = item["cost"]
                formatted_cost = (
                    f"₹{Decimal(str(cost)):,.2f}"
                    if cost is not None else "₹0.00"
                )

                values = [
                    item["maintenance_id"],
                    item["battery_id"],
                    item["battery_model"],
                    item["maintenance_date"],
                    item["issue_description"],
                    item["action_taken"] or "-",
                    item["technician_name"] or "-",
                    formatted_cost,
                    item["status"]
                ]

                for col, value in enumerate(values):
                    text = str(value)

                    ctk.CTkLabel(
                        self.table,
                        text=text,
                        text_color="#172033",
                        anchor="w",
                        wraplength=180
                    ).grid(
                        row=row_index,
                        column=col,
                        padx=10,
                        pady=10,
                        sticky="w"
                    )

            self.summary_label.configure(
                text=f"Total maintenance records: {len(records)}"
            )

            if not records:
                ctk.CTkLabel(
                    self.table,
                    text="No maintenance records yet. Click '+ Add Maintenance' to create one.",
                    font=ctk.CTkFont(size=15),
                    text_color="#64748B"
                ).grid(
                    row=1,
                    column=0,
                    columnspan=len(headers),
                    padx=20,
                    pady=35
                )

        except Exception as error:
            messagebox.showerror(
                "Maintenance Error",
                f"Could not load maintenance records.\n\n{error}",
                parent=self
            )

        finally:
            if db is not None:
                db.close()

    # =====================================================
    # ADD MAINTENANCE
    # =====================================================

    def add_maintenance(self):

        window = ctk.CTkToplevel(self)
        window.title("Add Maintenance Record")
        window.geometry("560x760")
        window.minsize(500, 650)
        window.transient(self.winfo_toplevel())
        window.grab_set()

        ctk.CTkLabel(
            window,
            text="New Maintenance Record",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#172033"
        ).pack(pady=(20, 15))

        form = ctk.CTkScrollableFrame(
            window,
            fg_color="transparent"
        )
        form.pack(fill="both", expand=True, padx=20, pady=5)

        fields = {}

        def add_field(label, key, placeholder=""):
            ctk.CTkLabel(
                form,
                text=label,
                anchor="w",
                text_color="#374151"
            ).pack(fill="x", padx=15, pady=(8, 3))

            entry = ctk.CTkEntry(
                form,
                height=36,
                placeholder_text=placeholder
            )
            entry.pack(fill="x", padx=15)

            fields[key] = entry

        ctk.CTkLabel(
            form,
            text="Maintenance ID will be generated automatically.",
            text_color="#64748B",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=15, pady=(0, 5))

        add_field(
            "Battery ID *",
            "battery",
            "Enter an existing battery ID, e.g. 1"
        )

        add_field(
            "Maintenance Date * (YYYY-MM-DD)",
            "date",
            "YYYY-MM-DD"
        )
        fields["date"].insert(0, date.today().isoformat())

        add_field(
            "Issue Description *",
            "issue",
            "Describe the problem"
        )

        add_field(
            "Action Taken",
            "action",
            "Describe the repair or service"
        )

        add_field(
            "Technician Name",
            "technician",
            "Enter technician name"
        )

        add_field(
            "Maintenance Cost (₹) *",
            "cost",
            "e.g. 1500.00"
        )
        fields["cost"].insert(0, "0.00")

        ctk.CTkLabel(
            form,
            text="Maintenance Status *",
            anchor="w",
            text_color="#374151"
        ).pack(fill="x", padx=15, pady=(10, 3))

        status_var = ctk.StringVar(value="Pending")

        ctk.CTkOptionMenu(
            form,
            variable=status_var,
            values=["Pending", "In Progress", "Completed"],
            height=36
        ).pack(fill="x", padx=15)

        # Load valid battery IDs for the user.
        db = None

        try:
            db = get_connection()
            with db.cursor() as cursor:
                cursor.execute("""
                    SELECT battery_id, battery_model
                    FROM battery
                    ORDER BY battery_id
                """)
                batteries = cursor.fetchall()

            if batteries:
                battery_help = "Available batteries: " + ", ".join(
                    f'{b["battery_id"]} ({b["battery_model"]})'
                    for b in batteries
                )
            else:
                battery_help = "No batteries found in the database."

            ctk.CTkLabel(
                form,
                text=battery_help,
                text_color="#64748B",
                font=ctk.CTkFont(size=11),
                wraplength=440,
                justify="left"
            ).pack(fill="x", padx=15, pady=(10, 5))

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Could not load battery information.\n\n{error}",
                parent=window
            )
            window.destroy()
            return

        finally:
            if db is not None:
                db.close()

        # =================================================
        # SAVE
        # =================================================

        def save():

            battery_text = fields["battery"].get().strip()
            date_text = fields["date"].get().strip()
            issue = fields["issue"].get().strip()
            action = fields["action"].get().strip()
            technician = fields["technician"].get().strip()
            cost_text = fields["cost"].get().strip()

            if not battery_text or not date_text or not issue or not cost_text:
                messagebox.showwarning(
                    "Missing Information",
                    "Please fill in Battery ID, Date, Issue Description and Cost.",
                    parent=window
                )
                return

            try:
                battery_id = int(battery_text)
                if battery_id <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning(
                    "Invalid Battery ID",
                    "Battery ID must be a positive whole number.",
                    parent=window
                )
                return

            try:
                maintenance_date = datetime.strptime(
                    date_text, "%Y-%m-%d"
                ).date()
            except ValueError:
                messagebox.showwarning(
                    "Invalid Date",
                    "Enter the date in YYYY-MM-DD format, e.g. 2026-10-13.",
                    parent=window
                )
                return

            if len(issue) > 10000 or len(action) > 10000:
                messagebox.showwarning(
                    "Text Too Long",
                    "Issue and action descriptions must be shorter than 10,000 characters.",
                    parent=window
                )
                return

            if len(technician) > 100:
                messagebox.showwarning(
                    "Technician Name Too Long",
                    "Technician name must be 100 characters or fewer.",
                    parent=window
                )
                return

            try:
                cost = Decimal(cost_text)
                if not cost.is_finite() or cost < 0:
                    raise InvalidOperation
                if cost > Decimal("9999999999.99"):
                    raise InvalidOperation
                cost = cost.quantize(Decimal("0.01"))
            except (InvalidOperation, ValueError):
                messagebox.showwarning(
                    "Invalid Cost",
                    "Enter a valid non-negative cost, e.g. 1500.00.",
                    parent=window
                )
                return

            db = None

            try:
                db = get_connection()

                with db.cursor() as cursor:
                    # Check the battery exists before inserting.
                    cursor.execute("""
                        SELECT battery_id
                        FROM battery
                        WHERE battery_id = %s
                    """, (battery_id,))

                    if cursor.fetchone() is None:
                        messagebox.showwarning(
                            "Battery Not Found",
                            f"No battery exists with ID {battery_id}.",
                            parent=window
                        )
                        return

                    cursor.execute("""
                        INSERT INTO maintenance (
                            battery_id,
                            maintenance_date,
                            issue_description,
                            action_taken,
                            technician_name,
                            cost,
                            status
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        RETURNING maintenance_id
                    """, (
                        battery_id,
                        maintenance_date,
                        issue,
                        action or None,
                        technician or None,
                        cost,
                        status_var.get()
                    ))

                    result = cursor.fetchone()
                    new_id = result["maintenance_id"]

                db.commit()

                messagebox.showinfo(
                    "Success",
                    f"Maintenance record #{new_id} added successfully.",
                    parent=window
                )

                window.destroy()
                self.load_records()

            except Exception as error:
                if db is not None:
                    db.rollback()

                messagebox.showerror(
                    "Database Error",
                    f"Could not save the maintenance record.\n\n{error}",
                    parent=window
                )

            finally:
                if db is not None:
                    db.close()

        ctk.CTkButton(
            window,
            text="Save Maintenance",
            height=45,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=save
        ).pack(fill="x", padx=35, pady=20)

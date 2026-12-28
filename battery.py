
import customtkinter as ctk
from tkinter import messagebox
from database import get_connection


BG_COLOR = "#F4F7FB"
NAVY = "#10233F"
TEXT_COLOR = "#1E293B"
MUTED_COLOR = "#64748B"
BLUE = "#2563EB"
GREEN = "#059669"


class BatteryPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color=BG_COLOR)

        self.selected_battery = None
        self.header_widgets = []

        self.create_header()
        self.create_search_bar()
        self.create_battery_table()
        self.create_details_panel()
        self.load_batteries()

    # ---------------------------------------------------------
    # HEADER
    # ---------------------------------------------------------

    def create_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 10))

        ctk.CTkLabel(
            header,
            text="Battery Asset Management",
            font=("Segoe UI", 27, "bold"),
            text_color=NAVY
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=(
                "Explore battery assets, review the latest health "
                "readings, and inspect lifecycle recommendations."
            ),
            font=("Segoe UI", 13),
            text_color=MUTED_COLOR
        ).pack(anchor="w", pady=(3, 0))

    # ---------------------------------------------------------
    # SEARCH BAR
    # ---------------------------------------------------------

    def create_search_bar(self):
        frame = ctk.CTkFrame(
            self,
            fg_color="white",
            corner_radius=12
        )
        frame.pack(fill="x", padx=30, pady=10)

        self.search_entry = ctk.CTkEntry(
            frame,
            placeholder_text="Search by battery ID, model or status...",
            height=42,
            width=420,
            font=("Segoe UI", 13)
        )
        self.search_entry.pack(
            side="left",
            padx=(15, 8),
            pady=15
        )
        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_batteries()
        )

        ctk.CTkButton(
            frame,
            text="Search",
            width=95,
            height=42,
            fg_color=BLUE,
            hover_color="#1D4ED8",
            command=self.search_batteries
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            frame,
            text="Show All",
            width=100,
            height=42,
            fg_color="#64748B",
            hover_color="#475569",
            command=self.reset_search
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            frame,
            text="Refresh",
            width=100,
            height=42,
            fg_color=GREEN,
            hover_color="#047857",
            command=self.load_batteries
        ).pack(side="right", padx=15)

    # ---------------------------------------------------------
    # BATTERY TABLE
    # ---------------------------------------------------------

    def create_battery_table(self):
        outer = ctk.CTkFrame(
            self,
            fg_color="white",
            corner_radius=12
        )
        outer.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(10, 20)
        )

        ctk.CTkLabel(
            outer,
            text="Battery Inventory",
            font=("Segoe UI", 18, "bold"),
            text_color=NAVY
        ).pack(anchor="w", padx=20, pady=(15, 5))

        self.table_scroll = ctk.CTkScrollableFrame(
            outer,
            fg_color="white"
        )
        self.table_scroll.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        self.table_header()

    def table_header(self):
        headers = [
            "Battery ID",
            "Model",
            "SOH",
            "Temperature",
            "Health Assessment",
            "Lifecycle Status",
            "Details"
        ]

        widths = [90, 210, 85, 110, 155, 135, 85]

        for column, heading in enumerate(headers):
            label = ctk.CTkLabel(
                self.table_scroll,
                text=heading,
                width=widths[column],
                font=("Segoe UI", 12, "bold"),
                text_color=MUTED_COLOR
            )
            label.grid(
                row=0,
                column=column,
                padx=4,
                pady=10,
                sticky="w"
            )
            self.header_widgets.append(label)

    def clear_table_rows(self):
        for widget in self.table_scroll.winfo_children():
            if widget not in self.header_widgets:
                widget.destroy()

    # ---------------------------------------------------------
    # DATABASE QUERY
    # ---------------------------------------------------------

    def fetch_batteries(self, search_text=""):
        query = """
            SELECT DISTINCT ON (b.battery_id)
                b.battery_id,
                b.battery_model,
                b.status,
                h.soh,
                h.temperature,
                h.recorded_at
            FROM battery AS b
            LEFT JOIN battery_health AS h
                ON h.battery_id = b.battery_id
            WHERE
                %s = ''
                OR CAST(b.battery_id AS TEXT) ILIKE %s
                OR b.battery_model ILIKE %s
                OR b.status ILIKE %s
            ORDER BY
                b.battery_id,
                h.recorded_at DESC NULLS LAST,
                h.health_id DESC NULLS LAST
        """

        search_pattern = f"%{search_text}%"

        db = None
        try:
            db = get_connection()
            with db.cursor() as cursor:
                cursor.execute(
                    query,
                    (
                        search_text,
                        search_pattern,
                        search_pattern,
                        search_pattern
                    )
                )
                return cursor.fetchall()
        finally:
            if db is not None:
                db.close()

    # ---------------------------------------------------------
    # LOAD AND DISPLAY
    # ---------------------------------------------------------

    def load_batteries(self):
        self.search_entry.delete(0, "end")
        self.refresh_table("")

    def reset_search(self):
        self.search_entry.delete(0, "end")
        self.refresh_table("")

    def search_batteries(self):
        search_text = self.search_entry.get().strip()
        self.refresh_table(search_text)

    def refresh_table(self, search_text):
        try:
            batteries = self.fetch_batteries(search_text)
            self.clear_table_rows()
            self.display_batteries(batteries)

            if not batteries:
                ctk.CTkLabel(
                    self.table_scroll,
                    text="No matching batteries found.",
                    font=("Segoe UI", 13),
                    text_color=MUTED_COLOR
                ).grid(
                    row=1,
                    column=0,
                    columnspan=7,
                    padx=15,
                    pady=25
                )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Unable to load battery inventory.\n\n{error}"
            )

    def display_batteries(self, batteries):
        for row_number, battery in enumerate(batteries, start=1):
            self.add_table_row(row_number, battery)

    def add_table_row(self, row_number, battery):
        soh = battery["soh"]
        temperature = battery["temperature"]

        values = [
            str(battery["battery_id"]),
            battery["battery_model"],
            f"{soh}%" if soh is not None else "-",
            f"{temperature} °C" if temperature is not None else "-",
            self.health_assessment(soh, temperature),
            battery["status"],
        ]

        widths = [90, 210, 85, 110, 155, 135]

        for column, value in enumerate(values):
            label = ctk.CTkLabel(
                self.table_scroll,
                text=str(value),
                width=widths[column],
                font=("Segoe UI", 12),
                text_color=TEXT_COLOR
            )
            label.grid(
                row=row_number,
                column=column,
                padx=4,
                pady=8,
                sticky="w"
            )

        ctk.CTkButton(
            self.table_scroll,
            text="View",
            width=75,
            height=30,
            fg_color=BLUE,
            hover_color="#1D4ED8",
            command=lambda bid=battery["battery_id"]:
                self.show_battery_details(bid)
        ).grid(
            row=row_number,
            column=6,
            padx=4,
            pady=5
        )

    # ---------------------------------------------------------
    # BATTERY HEALTH ASSESSMENT
    # ---------------------------------------------------------

    def health_assessment(self, soh, temperature):
        if soh is None:
            return "No health data"

        soh = float(soh)

        if soh < 40:
            assessment = "Recycling review"
        elif soh < 60:
            assessment = "Second-life review"
        elif soh < 80:
            assessment = "Maintenance review"
        else:
            assessment = "Healthy SOH"

        if temperature is not None and float(temperature) >= 40:
            assessment += " / Hot"

        return assessment

    # ---------------------------------------------------------
    # DETAILS
    # ---------------------------------------------------------

    def create_details_panel(self):
        self.details_window = None

    def show_battery_details(self, battery_id):
        db = None

        try:
            db = get_connection()

            query = """
                SELECT
                    b.battery_id,
                    b.battery_model,
                    b.status,
                    h.health_id,
                    h.soh,
                    h.temperature,
                    h.recorded_at
                FROM battery AS b
                LEFT JOIN battery_health AS h
                    ON h.battery_id = b.battery_id
                WHERE b.battery_id = %s
                ORDER BY
                    h.recorded_at DESC NULLS LAST,
                    h.health_id DESC NULLS LAST
                LIMIT 1
            """

            with db.cursor() as cursor:
                cursor.execute(query, (battery_id,))
                battery = cursor.fetchone()

            if battery:
                self.open_details_window(battery)
            else:
                messagebox.showinfo(
                    "Battery Not Found",
                    "This battery no longer exists in the database."
                )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Unable to retrieve battery details.\n\n{error}"
            )
        finally:
            if db is not None:
                db.close()

    def open_details_window(self, battery):
        if self.details_window is not None:
            try:
                if self.details_window.winfo_exists():
                    self.details_window.destroy()
            except Exception:
                pass

        window = ctk.CTkToplevel(self)
        self.details_window = window

        battery_id = battery["battery_id"]
        model = battery["battery_model"]
        soh = battery["soh"]
        temperature = battery["temperature"]
        status = battery["status"]
        recorded_at = battery["recorded_at"]

        window.title(f"Battery {battery_id} - Profile")
        window.geometry("760x650")
        window.minsize(600, 500)
        window.transient(self.winfo_toplevel())

        header = ctk.CTkFrame(
            window,
            fg_color=NAVY,
            corner_radius=0
        )
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text=f"Battery {battery_id}",
            font=("Segoe UI", 27, "bold"),
            text_color="white"
        ).pack(anchor="w", padx=25, pady=(20, 4))

        ctk.CTkLabel(
            header,
            text=model,
            font=("Segoe UI", 15),
            text_color="#CBD5E1"
        ).pack(anchor="w", padx=25, pady=(0, 20))

        content = ctk.CTkScrollableFrame(
            window,
            fg_color=BG_COLOR
        )
        content.pack(fill="both", expand=True, padx=12, pady=12)

        self.create_section(
            content,
            "Battery Information",
            [
                ("Battery ID", battery_id),
                ("Battery Model", model),
                ("Lifecycle Status", status),
            ]
        )

        self.create_section(
            content,
            "Latest Health Reading",
            [
                ("State of Health (SOH)", self.value(soh, "%")),
                ("Temperature", self.value(temperature, " °C")),
                ("Recorded At", self.value(recorded_at)),
                ("Health Assessment", self.health_assessment(
                    soh, temperature
                )),
            ]
        )

        self.create_section(
            content,
            "Lifecycle Recommendation",
            [
                ("Recommended Review", self.lifecycle_rule(soh)),
                (
                    "Important Note",
                    "This is a rule-based screening suggestion, "
                    "not a certified safety diagnosis."
                ),
            ]
        )

        ctk.CTkButton(
            window,
            text="Close",
            height=38,
            fg_color=BLUE,
            hover_color="#1D4ED8",
            command=window.destroy
        ).pack(pady=(0, 15))

        window.grab_set()

    # ---------------------------------------------------------
    # SECTION AND HELPERS
    # ---------------------------------------------------------

    def create_section(self, parent, title, values):
        section = ctk.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=12
        )
        section.pack(fill="x", padx=5, pady=8)

        ctk.CTkLabel(
            section,
            text=title,
            font=("Segoe UI", 17, "bold"),
            text_color=NAVY
        ).pack(anchor="w", padx=18, pady=(15, 8))

        for label_text, value_text in values:
            row = ctk.CTkFrame(section, fg_color="transparent")
            row.pack(fill="x", padx=18, pady=5)

            ctk.CTkLabel(
                row,
                text=str(label_text),
                width=190,
                anchor="w",
                font=("Segoe UI", 12),
                text_color=MUTED_COLOR
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=str(value_text),
                anchor="w",
                justify="left",
                wraplength=440,
                font=("Segoe UI", 12, "bold"),
                text_color=TEXT_COLOR
            ).pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(section, text="", height=5).pack()

    @staticmethod
    def value(value, suffix=""):
        if value is None:
            return "-"
        return f"{value}{suffix}"

    @staticmethod
    def lifecycle_rule(soh):
        if soh is None:
            return "Health data unavailable; inspect the battery."

        soh = float(soh)

        if soh >= 80:
            return "SOH >= 80%: suitable for further active-use assessment."
        elif soh >= 60:
            return "SOH 60-79.99%: maintenance and diagnostic review."
        elif soh >= 40:
            return "SOH 40-59.99%: assess for possible second-life use."
        else:
            return "SOH below 40%: specialist evaluation for recycling."


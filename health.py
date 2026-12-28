
import customtkinter as ctk
from tkinter import messagebox
from database import get_connection


# =========================================================
# THEME
# =========================================================

BG_COLOR = "#F4F7FB"
TEXT_COLOR = "#172033"
MUTED_COLOR = "#64748B"
CARD_COLOR = "#FFFFFF"


class HealthPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color=BG_COLOR)

        self.build_ui()
        self.load_health()

    # =====================================================
    # UI
    # =====================================================

    def build_ui(self):

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=25, pady=(20, 5))

        ctk.CTkLabel(
            header,
            text="Battery Health Monitoring",
            font=ctk.CTkFont(size=27, weight="bold"),
            text_color=TEXT_COLOR
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="Refresh",
            width=100,
            command=self.load_health
        ).pack(side="right")

        ctk.CTkLabel(
            self,
            text=(
                "Monitor battery condition using the latest recorded "
                "State of Health (SOH) and temperature."
            ),
            font=ctk.CTkFont(size=13),
            text_color=MUTED_COLOR
        ).pack(anchor="w", padx=27, pady=(0, 18))

        # Summary cards
        self.summary_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.summary_frame.pack(
            fill="x",
            padx=25,
            pady=(0, 18)
        )

        self.summary_values = {}

        summary_items = [
            ("Total Batteries", "total", "#2563EB"),
            ("Healthy", "healthy", "#16A34A"),
            ("Maintenance", "maintenance", "#D97706"),
            ("Second-Life", "second_life", "#7C3AED"),
            ("Recycling", "recycling", "#DC2626"),
        ]

        for column, (label, key, color) in enumerate(summary_items):

            card = ctk.CTkFrame(
                self.summary_frame,
                fg_color=CARD_COLOR,
                corner_radius=12
            )
            card.grid(
                row=0,
                column=column,
                padx=(0 if column == 0 else 8, 0),
                sticky="nsew"
            )

            self.summary_frame.grid_columnconfigure(
                column,
                weight=1
            )

            ctk.CTkLabel(
                card,
                text=label,
                font=ctk.CTkFont(size=11),
                text_color=MUTED_COLOR
            ).pack(padx=10, pady=(14, 4))

            value_label = ctk.CTkLabel(
                card,
                text="—",
                font=ctk.CTkFont(size=24, weight="bold"),
                text_color=color
            )
            value_label.pack(padx=10, pady=(0, 14))

            self.summary_values[key] = value_label

        # Search controls
        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.pack(fill="x", padx=25, pady=(0, 15))

        self.search = ctk.CTkEntry(
            controls,
            placeholder_text="Search by Battery ID or model...",
            width=330,
            height=38
        )
        self.search.pack(side="left", padx=(0, 10))

        self.search.bind(
            "<Return>",
            lambda event: self.load_health()
        )

        ctk.CTkButton(
            controls,
            text="Search",
            width=100,
            command=self.load_health
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            controls,
            text="Clear",
            width=80,
            fg_color="#64748B",
            hover_color="#475569",
            command=self.clear_search
        ).pack(side="left")

        self.result_label = ctk.CTkLabel(
            controls,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=MUTED_COLOR
        )
        self.result_label.pack(side="right", padx=5)

        # Table
        self.table = ctk.CTkScrollableFrame(
            self,
            fg_color=CARD_COLOR,
            corner_radius=12
        )
        self.table.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 20)
        )

    # =====================================================
    # CONDITION CLASSIFICATION
    # =====================================================

    @staticmethod
    def classify_soh(soh):

        if soh >= 80:
            return "Healthy", "#16A34A"

        if soh >= 60:
            return "Maintenance Review", "#D97706"

        if soh >= 40:
            return "Second-Life Review", "#7C3AED"

        return "Recycling Review", "#DC2626"

    # =====================================================
    # CLEAR SEARCH
    # =====================================================

    def clear_search(self):

        self.search.delete(0, "end")
        self.load_health()

    # =====================================================
    # SUMMARY CARDS
    # =====================================================

    def update_summary(self, records):

        counts = {
            "total": len(records),
            "healthy": 0,
            "maintenance": 0,
            "second_life": 0,
            "recycling": 0
        }

        for record in records:

            soh = float(record["soh"])

            if soh >= 80:
                counts["healthy"] += 1
            elif soh >= 60:
                counts["maintenance"] += 1
            elif soh >= 40:
                counts["second_life"] += 1
            else:
                counts["recycling"] += 1

        for key, value in counts.items():
            self.summary_values[key].configure(text=str(value))

    # =====================================================
    # LOAD HEALTH RECORDS
    # =====================================================

    def load_health(self):

        search_text = self.search.get().strip()

        db = None

        try:

            db = get_connection()

            with db.cursor() as cursor:

                # Select only the latest reading per battery.
                # PostgreSQL DISTINCT ON chooses the newest
                # recorded_at value for each battery_id.
                cursor.execute(
                    """
                    SELECT DISTINCT ON (b.battery_id)
                        b.battery_id,
                        b.battery_model,
                        b.status,
                        h.recorded_at,
                        h.soh,
                        h.temperature
                    FROM battery AS b
                    JOIN battery_health AS h
                        ON h.battery_id = b.battery_id
                    WHERE (
                        %s = ''
                        OR CAST(b.battery_id AS TEXT) ILIKE %s
                        OR b.battery_model ILIKE %s
                    )
                    ORDER BY
                        b.battery_id,
                        h.recorded_at DESC,
                        h.health_id DESC
                    """,
                    (
                        search_text,
                        f"%{search_text}%",
                        f"%{search_text}%"
                    )
                )

                records = cursor.fetchall()

            # Update summary cards from the displayed results.
            self.update_summary(records)

            # Clear previous table content.
            for widget in self.table.winfo_children():
                widget.destroy()

            headers = [
                "BATTERY ID",
                "BATTERY MODEL",
                "RECORDED AT",
                "SOH",
                "TEMPERATURE",
                "CONDITION",
                "LIFECYCLE STATUS"
            ]

            for column, heading in enumerate(headers):

                self.table.grid_columnconfigure(
                    column,
                    weight=1
                )

                ctk.CTkLabel(
                    self.table,
                    text=heading,
                    font=ctk.CTkFont(size=11, weight="bold"),
                    text_color="#475569"
                ).grid(
                    row=0,
                    column=column,
                    padx=8,
                    pady=14,
                    sticky="w"
                )

            if not records:

                ctk.CTkLabel(
                    self.table,
                    text="No matching battery health records found.",
                    font=ctk.CTkFont(size=15),
                    text_color=MUTED_COLOR
                ).grid(
                    row=1,
                    column=0,
                    columnspan=len(headers),
                    padx=20,
                    pady=35
                )

                self.result_label.configure(text="0 batteries")
                return

            for row_index, record in enumerate(records, start=1):

                soh = float(record["soh"])
                temperature = float(record["temperature"])

                condition, condition_color = self.classify_soh(soh)

                recorded_at = record["recorded_at"]

                if hasattr(recorded_at, "strftime"):
                    recorded_at = recorded_at.strftime(
                        "%d %b %Y, %H:%M"
                    )
                else:
                    recorded_at = str(recorded_at)

                values = [
                    record["battery_id"],
                    record["battery_model"],
                    recorded_at,
                    f"{soh:.1f}%",
                    f"{temperature:.1f} °C",
                ]

                for column, value in enumerate(values):

                    ctk.CTkLabel(
                        self.table,
                        text=str(value),
                        font=ctk.CTkFont(size=12),
                        text_color=TEXT_COLOR
                    ).grid(
                        row=row_index,
                        column=column,
                        padx=8,
                        pady=12,
                        sticky="w"
                    )

                ctk.CTkLabel(
                    self.table,
                    text=condition,
                    font=ctk.CTkFont(size=11, weight="bold"),
                    text_color=condition_color
                ).grid(
                    row=row_index,
                    column=5,
                    padx=8,
                    pady=12,
                    sticky="w"
                )

                ctk.CTkLabel(
                    self.table,
                    text=str(record["status"]),
                    font=ctk.CTkFont(size=11),
                    text_color=TEXT_COLOR
                ).grid(
                    row=row_index,
                    column=6,
                    padx=8,
                    pady=12,
                    sticky="w"
                )

            self.result_label.configure(
                text=f"{len(records)} batteries"
            )

        except Exception as error:

            messagebox.showerror(
                "Battery Health Error",
                "Could not load battery health data.\n\n"
                f"{error}"
            )

        finally:

            if db is not None:
                db.close()

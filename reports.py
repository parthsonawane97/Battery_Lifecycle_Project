import customtkinter as ctk
from database import get_connection

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class ReportsPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(
            parent,
            fg_color="#F4F7FB"
        )

        self.build_ui()
        self.load_reports()

    # =====================================================
    # UI
    # =====================================================

    def build_ui(self):

        ctk.CTkLabel(
            self,
            text="Reports & Analytics",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#172033"
        ).pack(
            anchor="w",
            padx=25,
            pady=(20, 5)
        )

        ctk.CTkLabel(
            self,
            text="Management-level battery lifecycle insights",
            font=ctk.CTkFont(size=14),
            text_color="#6B7280"
        ).pack(
            anchor="w",
            padx=25
        )

        self.stats_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.stats_frame.pack(
            fill="x",
            padx=25,
            pady=20
        )

        self.chart_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.chart_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 20)
        )

    # =====================================================
    # REPORTS
    # =====================================================

    def load_reports(self):

        db = get_connection()
        cursor = db.cursor(dictionary=True)

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM Battery
        """)

        total = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT AVG(SOH) AS avg_soh
            FROM Battery_Health
        """)

        avg_soh = cursor.fetchone()["avg_soh"]

        cursor.execute("""
            SELECT SUM(Cost) AS maintenance_cost
            FROM Maintenance
        """)

        maintenance_cost = cursor.fetchone()["maintenance_cost"] or 0

        cursor.execute("""
            SELECT SUM(Cost) AS replacement_cost
            FROM Replacement
        """)

        replacement_cost = cursor.fetchone()["replacement_cost"] or 0

        cursor.execute("""
            SELECT Status, COUNT(*) AS total
            FROM Battery
            GROUP BY Status
        """)

        status_data = cursor.fetchall()

        cursor.close()
        db.close()

        # Statistics cards
        self.create_stat_card(
            "Total Batteries",
            str(total),
            "#2563EB"
        )

        self.create_stat_card(
            "Average SOH",
            f"{float(avg_soh):.2f}%",
            "#16A34A"
        )

        self.create_stat_card(
            "Maintenance Cost",
            f"₹{maintenance_cost:,.0f}",
            "#F59E0B"
        )

        self.create_stat_card(
            "Replacement Cost",
            f"₹{replacement_cost:,.0f}",
            "#7C3AED"
        )

        # Chart
        self.create_chart(status_data)

    # =====================================================
    # STAT CARD
    # =====================================================

    def create_stat_card(self, title, value, color):

        card = ctk.CTkFrame(
            self.stats_frame,
            fg_color="white",
            corner_radius=15
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=6
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#64748B"
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 4)
        )

        ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=color
        ).pack(
            anchor="w",
            padx=18,
            pady=(0, 18)
        )

    # =====================================================
    # CHART
    # =====================================================

    def create_chart(self, status_data):

        chart_box = ctk.CTkFrame(
            self.chart_frame,
            fg_color="white",
            corner_radius=15
        )

        chart_box.pack(
            fill="both",
            expand=True
        )

        labels = []
        values = []

        for item in status_data:
            labels.append(item["Status"])
            values.append(item["total"])

        fig, ax = plt.subplots(
            figsize=(7, 4.5)
        )

        ax.bar(
            labels,
            values
        )

        ax.set_title(
            "Battery Lifecycle Status Distribution"
        )

        ax.set_xlabel(
            "Lifecycle Status"
        )

        ax.set_ylabel(
            "Number of Batteries"
        )

        ax.tick_params(
            axis="x",
            rotation=20
        )

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(
            fig,
            master=chart_box
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )
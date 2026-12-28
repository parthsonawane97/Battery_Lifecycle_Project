import customtkinter as ctk
from tkinter import messagebox

from database import get_connection

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class CostAnalysisPage(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color="#F4F7FB"
        )

        self.create_ui()
        self.load_analysis()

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
            text="💰 Replacement vs Maintenance Analysis",
            font=("Segoe UI", 26, "bold"),
            text_color="#10233F"
        ).pack(
            side="left"
        )

        ctk.CTkButton(
            header,
            text="🔄 Refresh",
            width=110,
            command=self.load_analysis
        ).pack(
            side="right"
        )

        ctk.CTkLabel(
            self,
            text=(
                "Compare maintenance spending with replacement cost "
                "to support lifecycle decisions."
            ),
            font=("Segoe UI", 13),
            text_color="#64748B"
        ).pack(
            anchor="w",
            padx=27
        )

        # Summary

        self.summary = ctk.CTkFrame(
            self,
            fg_color="white",
            corner_radius=12
        )

        self.summary.pack(
            fill="x",
            padx=25,
            pady=15
        )

        self.summary_label = ctk.CTkLabel(
            self.summary,
            text="Loading...",
            font=("Segoe UI", 15, "bold"),
            text_color="#1E293B"
        )

        self.summary_label.pack(
            padx=20,
            pady=20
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
            pady=(0, 20)
        )

    # =====================================================
    # LOAD ANALYSIS
    # =====================================================

    def load_analysis(self):

        for widget in self.table_frame.winfo_children():
            widget.destroy()

        try:

            db = get_connection()
            cursor = db.cursor(dictionary=True)

            query = """

            SELECT

                b.Battery_ID,
                b.Battery_Model,
                b.Status,
                b.SOH,

                COALESCE(
                    (
                        SELECT SUM(m.Cost)
                        FROM Maintenance m
                        WHERE m.Battery_ID = b.Battery_ID
                    ),
                    0
                ) AS Maintenance_Cost,

                COALESCE(
                    (
                        SELECT SUM(r.Cost)
                        FROM Replacement r
                        WHERE r.Old_Battery_ID = b.Battery_ID
                    ),
                    b.Purchase_Cost
                ) AS Replacement_Cost

            FROM
                (
                    SELECT
                        b.Battery_ID,
                        b.Battery_Model,
                        b.Status,
                        h.SOH,
                        b.Purchase_Cost
                    FROM Battery b

                    LEFT JOIN Battery_Health h
                    ON b.Battery_ID = h.Battery_ID
                ) b

            ORDER BY b.Battery_ID;

            """

            cursor.execute(query)

            records = cursor.fetchall()

            cursor.close()
            db.close()

            total_maintenance = 0
            total_replacement = 0

            for record in records:

                total_maintenance += float(
                    record["Maintenance_Cost"] or 0
                )

                total_replacement += float(
                    record["Replacement_Cost"] or 0
                )

            self.summary_label.configure(
                text=(
                    f"Total Maintenance Cost: "
                    f"₹{total_maintenance:,.0f}"
                    f"     |     "
                    f"Replacement Benchmark: "
                    f"₹{total_replacement:,.0f}"
                )
            )

            headers = [
                "Battery",
                "Model",
                "SOH",
                "Maintenance Cost",
                "Replacement Cost",
                "Ratio",
                "Decision"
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
                    padx=12,
                    pady=10,
                    sticky="w"
                )

            for row, record in enumerate(
                records,
                start=1
            ):

                maintenance = float(
                    record["Maintenance_Cost"] or 0
                )

                replacement = float(
                    record["Replacement_Cost"] or 0
                )

                soh = float(
                    record["SOH"] or 0
                )

                if replacement > 0:

                    ratio = (
                        maintenance /
                        replacement
                    ) * 100

                else:

                    ratio = 0

                # Project decision rule

                if soh < 40:

                    decision = "REPLACEMENT"

                elif ratio >= 50:

                    decision = "REPLACEMENT REVIEW"

                elif ratio >= 30:

                    decision = "MONITOR"

                else:

                    decision = "CONTINUE"

                values = [
                    record["Battery_ID"],
                    record["Battery_Model"],
                    f"{soh:.1f}%",
                    f"₹{maintenance:,.0f}",
                    f"₹{replacement:,.0f}",
                    f"{ratio:.1f}%",
                    decision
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
                        padx=12,
                        pady=7,
                        sticky="w"
                    )

        except Exception as e:

            messagebox.showerror(
                "Cost Analysis Error",
                str(e)
            )

import customtkinter as ctk
from tkinter import messagebox
from database import get_connection

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class HealthTrendsPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F4F7FB")
        self.create_ui()

    def create_ui(self):

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=25, pady=(20, 10))

        ctk.CTkLabel(
            header,
            text="📈 Battery Health Trends",
            font=("Segoe UI", 26, "bold"),
            text_color="#10233F"
        ).pack(side="left")

        self.battery_entry = ctk.CTkEntry(
            header,
            width=160,
            placeholder_text="Battery ID (1–10)"
        )
        self.battery_entry.pack(side="right", padx=5)

        ctk.CTkButton(
            header,
            text="Show Trend",
            width=120,
            command=self.show_trend
        ).pack(side="right", padx=5)

        ctk.CTkLabel(
            self,
            text="Track battery State of Health (SOH) and temperature over time.",
            font=("Segoe UI", 13),
            text_color="#64748B"
        ).pack(anchor="w", padx=27)

        self.chart_frame = ctk.CTkFrame(
            self,
            fg_color="white",
            corner_radius=12
        )
        self.chart_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        self.show_message(
            "Enter a Battery ID from 1 to 10\nand click 'Show Trend'"
        )

    def show_message(self, text):
        for widget in self.chart_frame.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.chart_frame,
            text=text,
            font=("Segoe UI", 18),
            text_color="#64748B"
        ).pack(expand=True)

    def show_trend(self):

        battery_id = self.battery_entry.get().strip()

        if not battery_id:
            messagebox.showwarning(
                "Battery ID Required",
                "Please enter a Battery ID."
            )
            return

        try:
            battery_id = int(battery_id)
            if battery_id < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Battery ID",
                "Enter a positive whole number, such as 1 or 10."
            )
            return

        db = None

        try:
            db = get_connection()

            with db.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        b.battery_model,
                        h.recorded_at,
                        h.soh,
                        h.temperature
                    FROM battery AS b
                    JOIN battery_health AS h
                        ON b.battery_id = h.battery_id
                    WHERE b.battery_id = %s
                    ORDER BY h.recorded_at ASC
                    """,
                    (battery_id,)
                )
                records = cursor.fetchall()

            if not records:
                self.show_message(
                    f"No health records found for Battery {battery_id}."
                )
                return

            dates = [record["recorded_at"] for record in records]
            soh = [float(record["soh"]) for record in records]
            temperatures = [
                float(record["temperature"]) for record in records
            ]
            model = records[0]["battery_model"]

            self.show_message("")

            figure = plt.Figure(figsize=(10, 6), dpi=100)
            ax1 = figure.add_subplot(111)

            ax1.plot(
                dates,
                soh,
                marker="o",
                linewidth=2,
                label="SOH (%)"
            )
            ax1.set_xlabel("Recorded Date")
            ax1.set_ylabel("State of Health (%)")
            ax1.set_ylim(0, 105)
            ax1.grid(True, alpha=0.3)

            ax1.xaxis.set_major_formatter(
                mdates.DateFormatter("%d %b")
            )
            figure.autofmt_xdate()

            ax2 = ax1.twinx()
            ax2.plot(
                dates,
                temperatures,
                marker="s",
                linewidth=2,
                label="Temperature (°C)"
            )
            ax2.set_ylabel("Temperature (°C)")

            ax1.set_title(
                f"{model} — Battery {battery_id}\n"
                "Health & Temperature Trends",
                fontsize=14,
                fontweight="bold"
            )

            lines1, labels1 = ax1.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            ax1.legend(
                lines1 + lines2,
                labels1 + labels2,
                loc="best"
            )

            figure.tight_layout()

            canvas = FigureCanvasTkAgg(
                figure,
                master=self.chart_frame
            )
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

            self.current_figure = figure
            self.current_canvas = canvas

        except Exception as e:
            messagebox.showerror(
                "Health Trend Error",
                f"Could not load battery history.\n\n{e}"
            )

        finally:
            if db is not None:
                db.close()

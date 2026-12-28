import customtkinter as ctk
from database import get_dashboard_data


class DashboardPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(
            parent,
            fg_color="#F4F7FB"
        )

        self.build_ui()
        self.refresh()

    # =====================================================
    # BUILD DASHBOARD
    # =====================================================

    def build_ui(self):

        # -------------------------------------------------
        # TITLE
        # -------------------------------------------------

        title_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        title_frame.pack(
            fill="x",
            padx=25,
            pady=(20, 5)
        )

        ctk.CTkLabel(
            title_frame,
            text="Battery Lifecycle Dashboard",
            font=ctk.CTkFont(
                size=28,
                weight="bold"
            ),
            text_color="#172033"
        ).pack(
            anchor="w"
        )

        ctk.CTkLabel(
            title_frame,
            text="Real-time overview of EV battery assets",
            font=ctk.CTkFont(size=14),
            text_color="#6B7280"
        ).pack(
            anchor="w",
            pady=(3, 0)
        )

        # -------------------------------------------------
        # STAT CARDS
        # -------------------------------------------------

        self.cards_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.cards_frame.pack(
            fill="x",
            padx=25,
            pady=20
        )

        self.total_card = self.create_card(
            "TOTAL BATTERIES",
            "0",
            "#2563EB"
        )

        self.active_card = self.create_card(
            "ACTIVE",
            "0",
            "#16A34A"
        )

        self.maintenance_card = self.create_card(
            "MAINTENANCE",
            "0",
            "#F59E0B"
        )

        self.recycling_card = self.create_card(
            "RECYCLING",
            "0",
            "#DC2626"
        )

        self.secondlife_card = self.create_card(
            "SECOND-LIFE",
            "0",
            "#7C3AED"
        )

        # -------------------------------------------------
        # LOWER AREA
        # -------------------------------------------------

        lower = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        lower.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 20)
        )

        # -------------------------------------------------
        # HEALTH BOX
        # -------------------------------------------------

        health_box = ctk.CTkFrame(
            lower,
            corner_radius=15,
            fg_color="white"
        )

        health_box.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        ctk.CTkLabel(
            health_box,
            text="Battery Health Distribution",
            font=ctk.CTkFont(
                size=19,
                weight="bold"
            ),
            text_color="#172033"
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 15)
        )

        self.health_container = ctk.CTkFrame(
            health_box,
            fg_color="transparent"
        )

        self.health_container.pack(
            fill="both",
            expand=True,
            padx=20
        )

        # -------------------------------------------------
        # ALERT BOX
        # -------------------------------------------------

        alert_box = ctk.CTkFrame(
            lower,
            corner_radius=15,
            fg_color="white"
        )

        alert_box.pack(
            side="right",
            fill="both",
            expand=True,
            padx=(10, 0)
        )

        ctk.CTkLabel(
            alert_box,
            text="Priority Attention",
            font=ctk.CTkFont(
                size=19,
                weight="bold"
            ),
            text_color="#172033"
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 5)
        )

        ctk.CTkLabel(
            alert_box,
            text="Batteries requiring monitoring",
            font=ctk.CTkFont(size=12),
            text_color="#6B7280"
        ).pack(
            anchor="w",
            padx=20
        )

        self.alert_container = ctk.CTkScrollableFrame(
            alert_box,
            fg_color="transparent"
        )

        self.alert_container.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

    # =====================================================
    # CREATE CARD
    # =====================================================

    def create_card(self, title, value, accent):

        card = ctk.CTkFrame(
            self.cards_frame,
            corner_radius=15,
            fg_color="white"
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
            font=ctk.CTkFont(
                size=12,
                weight="bold"
            ),
            text_color="#6B7280"
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 3)
        )

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(
                size=30,
                weight="bold"
            ),
            text_color=accent
        )

        value_label.pack(
            anchor="w",
            padx=18,
            pady=(0, 18)
        )

        return value_label

    # =====================================================
    # REFRESH DASHBOARD
    # =====================================================

    def refresh(self):

        try:

            data = get_dashboard_data()

            self.total_card.configure(
                text=str(data["total"])
            )

            self.active_card.configure(
                text=str(data["active"])
            )

            self.maintenance_card.configure(
                text=str(data["maintenance"])
            )

            self.recycling_card.configure(
                text=str(data["recycling"])
            )

            self.secondlife_card.configure(
                text=str(data["second_life"])
            )

            self.update_health(data)

            self.update_alerts(
                data["alerts"]
            )

        except Exception as e:

            print(
                "Dashboard Error:",
                e
            )

    # =====================================================
    # HEALTH DISTRIBUTION
    # =====================================================

    def update_health(self, data):

        for widget in self.health_container.winfo_children():
            widget.destroy()

        health_data = [
            (
                "Healthy",
                data["healthy"],
                "#16A34A"
            ),
            (
                "Maintenance",
                data["maintenance_health"],
                "#F59E0B"
            ),
            (
                "Second-Life",
                data["second_life_health"],
                "#7C3AED"
            ),
            (
                "Recycling",
                data["recycling_health"],
                "#DC2626"
            )
        ]

        total = sum(
            item[1]
            for item in health_data
        )

        for name, count, color in health_data:

            row = ctk.CTkFrame(
                self.health_container,
                fg_color="transparent"
            )

            row.pack(
                fill="x",
                pady=8
            )

            ctk.CTkLabel(
                row,
                text=name,
                width=110,
                anchor="w",
                font=ctk.CTkFont(size=13),
                text_color="#374151"
            ).pack(
                side="left"
            )

            progress = ctk.CTkProgressBar(
                row,
                height=12,
                corner_radius=6,
                progress_color=color
            )

            progress.pack(
                side="left",
                fill="x",
                expand=True,
                padx=10
            )

            percentage = (
                count / total
                if total
                else 0
            )

            progress.set(
                percentage
            )

            ctk.CTkLabel(
                row,
                text=str(count),
                width=40,
                font=ctk.CTkFont(
                    size=13,
                    weight="bold"
                ),
                text_color="#172033"
            ).pack(
                side="right"
            )

    # =====================================================
    # PRIORITY ALERTS
    # =====================================================

    def update_alerts(self, alerts):

        for widget in self.alert_container.winfo_children():
            widget.destroy()

        if not alerts:

            ctk.CTkLabel(
                self.alert_container,
                text="No priority alerts 🎉",
                text_color="#16A34A",
                font=ctk.CTkFont(size=14)
            ).pack(
                pady=30
            )

            return

        for item in alerts:

            frame = ctk.CTkFrame(
                self.alert_container,
                corner_radius=10,
                fg_color="#F8FAFC"
            )

            frame.pack(
                fill="x",
                pady=5
            )

            ctk.CTkLabel(
                frame,
                text=f"Battery {item['Battery_ID']}",
                font=ctk.CTkFont(
                    size=13,
                    weight="bold"
                ),
                text_color="#172033"
            ).pack(
                anchor="w",
                padx=12,
                pady=(8, 0)
            )

            ctk.CTkLabel(
                frame,
                text=item["Battery_Model"],
                font=ctk.CTkFont(size=12),
                text_color="#6B7280"
            ).pack(
                anchor="w",
                padx=12
            )

            ctk.CTkLabel(
                frame,
                text=(
                    f"SOH: {item['SOH']}%    "
                    f"Temperature: {item['Temperature']}°C"
                ),
                font=ctk.CTkFont(
                    size=12,
                    weight="bold"
                ),
                text_color="#DC2626"
            ).pack(
                anchor="w",
                padx=12,
                pady=(2, 8)
            )
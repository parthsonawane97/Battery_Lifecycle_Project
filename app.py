
import customtkinter as ctk
from tkinter import messagebox
import traceback

from database import test_connection

from dashboard import DashboardPage
from battery import BatteryPage
from health import HealthPage
from maintenance import MaintenancePage
from reports import ReportsPage
from vehicle import VehiclePage

from login import LoginPage
from audit import AuditPage
from health_trends import HealthTrendsPage
from cost_analysis import CostAnalysisPage


# =========================================================
# APPLICATION SETTINGS
# =========================================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# Centralized design colors
COLORS = {
    "sidebar": "#142238",
    "sidebar_hover": "#263A55",
    "sidebar_active": "#2563EB",
    "sidebar_text": "#CBD5E1",
    "sidebar_muted": "#8FA3BD",
    "background": "#F3F6FB",
    "surface": "#FFFFFF",
    "text": "#172033",
    "muted": "#64748B",
    "border": "#E2E8F0",
    "success": "#15803D",
    "danger": "#DC2626",
}


# =========================================================
# MAIN APPLICATION
# =========================================================

class BatteryLifecycleApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title(
            "Dashboard | Battery Asset & Lifecycle Management"
        )
        self.geometry("1440x900")
        self.minsize(1100, 700)
        self.configure(fg_color=COLORS["background"])

        self.current_page = None
        self.nav_buttons = {}

        self.build_layout()
        self.show_dashboard()

    # =====================================================
    # MAIN LAYOUT
    # =====================================================

    def build_layout(self):

        # ---------------- Sidebar ----------------

        self.sidebar = ctk.CTkFrame(
            self,
            width=245,
            corner_radius=0,
            fg_color=COLORS["sidebar"]
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Brand icon
        ctk.CTkLabel(
            self.sidebar,
            text="⚡",
            font=ctk.CTkFont(size=34, weight="bold"),
            text_color="#60A5FA"
        ).pack(pady=(27, 5))

        # Brand name
        ctk.CTkLabel(
            self.sidebar,
            text="BATTERY",
            font=ctk.CTkFont(size=19, weight="bold"),
            text_color="#FFFFFF"
        ).pack()

        ctk.CTkLabel(
            self.sidebar,
            text="LIFECYCLE MANAGER",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=COLORS["sidebar_muted"]
        ).pack(pady=(2, 25))

        # Navigation section label
        ctk.CTkLabel(
            self.sidebar,
            text="WORKSPACE",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#7187A4",
            anchor="w"
        ).pack(fill="x", padx=22, pady=(0, 8))

        # ---------------- Navigation ----------------

        navigation = [
            ("Dashboard", "⌂", self.show_dashboard),
            ("Batteries", "▣", self.show_batteries),
            ("Battery Health", "♥", self.show_health),
            ("Maintenance", "⚙", self.show_maintenance),
            ("Reports", "▤", self.show_reports),
            ("Vehicles", "▰", self.show_vehicles),
            ("Audit Log", "≡", self.show_audit),
            ("Health Trends", "⌁", self.show_health_trends),
            ("Cost Analysis", "▥", self.show_cost_analysis),
        ]

        for page_key, icon_text, command in navigation:
            self.create_nav_button(
                page_key,
                icon_text,
                command
            )

        # ---------------- Sidebar footer ----------------

        ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color="#2A3B52",
            corner_radius=0
        ).pack(side="bottom", fill="x", padx=18, pady=(0, 12))

        ctk.CTkLabel(
            self.sidebar,
            text="EV BATTERY ASSET SYSTEM\nVersion 1.0",
            font=ctk.CTkFont(size=10),
            text_color="#7187A4",
            justify="left"
        ).pack(side="bottom", anchor="w", padx=22, pady=(0, 18))

        # ---------------- Main area ----------------

        self.main_area = ctk.CTkFrame(
            self,
            fg_color=COLORS["background"],
            corner_radius=0
        )
        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        # ---------------- Top bar ----------------

        self.topbar = ctk.CTkFrame(
            self.main_area,
            height=72,
            corner_radius=0,
            fg_color=COLORS["surface"]
        )
        self.topbar.pack(fill="x")
        self.topbar.pack_propagate(False)

        ctk.CTkLabel(
            self.topbar,
            text="EV Battery Asset & Lifecycle Management",
            font=ctk.CTkFont(size=19, weight="bold"),
            text_color=COLORS["text"]
        ).pack(side="left", padx=28)

        # Top-bar right section
        status_frame = ctk.CTkFrame(
            self.topbar,
            fg_color="#F0FDF4",
            corner_radius=18,
            border_width=1,
            border_color="#BBF7D0"
        )
        status_frame.pack(side="right", padx=25, pady=18)

        try:
            connected = test_connection()
        except Exception:
            connected = False
            traceback.print_exc()

        self.database_status = ctk.CTkLabel(
            status_frame,
            text=(
                "●  DATABASE ONLINE"
                if connected
                else "●  DATABASE OFFLINE"
            ),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=(
                COLORS["success"]
                if connected
                else COLORS["danger"]
            )
        )
        self.database_status.pack(
            padx=13,
            pady=7
        )

        # ---------------- Page container ----------------

        self.page_container = ctk.CTkFrame(
            self.main_area,
            fg_color=COLORS["background"],
            corner_radius=0
        )
        self.page_container.pack(
            fill="both",
            expand=True
        )

    # =====================================================
    # NAVIGATION BUTTON
    # =====================================================

    def create_nav_button(
        self,
        page_key,
        icon_text,
        command
    ):

        button = ctk.CTkButton(
            self.sidebar,
            text=f"{icon_text}    {page_key}",
            height=44,
            corner_radius=9,
            anchor="w",
            fg_color="transparent",
            hover_color=COLORS["sidebar_hover"],
            text_color=COLORS["sidebar_text"],
            font=ctk.CTkFont(size=13),
            command=command
        )

        button.pack(
            fill="x",
            padx=12,
            pady=3
        )

        self.nav_buttons[page_key] = button

    # =====================================================
    # ACTIVE NAVIGATION STYLING
    # =====================================================

    def update_active_navigation(self, active_page):

        for page_key, button in self.nav_buttons.items():

            if page_key == active_page:
                button.configure(
                    fg_color=COLORS["sidebar_active"],
                    hover_color="#1D4ED8",
                    text_color="#FFFFFF",
                    font=ctk.CTkFont(
                        size=13,
                        weight="bold"
                    )
                )

            else:
                button.configure(
                    fg_color="transparent",
                    hover_color=COLORS["sidebar_hover"],
                    text_color=COLORS["sidebar_text"],
                    font=ctk.CTkFont(size=13)
                )

    # =====================================================
    # PAGE SWITCHING
    # =====================================================

    def open_page(self, page_class, page_name):

        try:
            # Build the new page first.
            new_page = page_class(self.page_container)

            # Replace the existing page only if construction succeeds.
            if self.current_page is not None:
                self.current_page.destroy()

            self.current_page = new_page
            self.current_page.pack(
                fill="both",
                expand=True
            )

            # Update selected navigation item.
            self.update_active_navigation(page_name)

            # Update window title.
            self.title(
                f"{page_name} | Battery Asset & Lifecycle Management"
            )

        except Exception as error:
            traceback.print_exc()

            messagebox.showerror(
                f"{page_name} Error",
                f"Could not open {page_name}.\n\n"
                f"Error: {error}\n\n"
                "Check the VS Code terminal for more details.",
                parent=self
            )

    # =====================================================
    # PAGE NAVIGATION METHODS
    # =====================================================

    def show_dashboard(self):
        self.open_page(DashboardPage, "Dashboard")

    def show_batteries(self):
        self.open_page(BatteryPage, "Batteries")

    def show_health(self):
        self.open_page(HealthPage, "Battery Health")

    def show_maintenance(self):
        self.open_page(MaintenancePage, "Maintenance")

    def show_reports(self):
        self.open_page(ReportsPage, "Reports")

    def show_vehicles(self):
        self.open_page(VehiclePage, "Vehicles")

    def show_audit(self):
        self.open_page(AuditPage, "Audit Log")

    def show_health_trends(self):
        self.open_page(HealthTrendsPage, "Health Trends")

    def show_cost_analysis(self):
        self.open_page(CostAnalysisPage, "Cost Analysis")


# =========================================================
# START APPLICATION
# =========================================================

if __name__ == "__main__":
    app = BatteryLifecycleApp()
    app.mainloop()

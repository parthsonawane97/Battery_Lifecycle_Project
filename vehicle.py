
import customtkinter as ctk
from tkinter import messagebox
from datetime import date, datetime
from database import get_connection


class VehiclePage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F4F7FB")

        self.create_ui()
        self.load_vehicles()
        self.load_assignments()
        self.load_battery_options()
        self.load_remove_replace_options()
    # =========================================================
    # MAIN UI
    # =========================================================

    def create_ui(self):

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=25, pady=(20, 10))

        ctk.CTkLabel(
            header,
            text="Vehicles & Battery Assignment",
            font=("Segoe UI", 26, "bold"),
            text_color="#10233F"
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="Refresh",
            width=100,
            command=self.refresh_all
        ).pack(side="right")

        ctk.CTkLabel(
            self,
            text="Manage EV vehicles and their battery assignments",
            font=("Segoe UI", 13),
            text_color="#64748B"
        ).pack(anchor="w", padx=27)

        self.tabs = ctk.CTkTabview(self, corner_radius=12)
        self.tabs.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

       
        self.tabs.add("Vehicle Fleet")
        self.tabs.add("Battery Assignments")
        self.tabs.add("Assign Battery")
        self.tabs.add("Remove / Replace Battery")

        self.create_vehicle_tab()
        self.create_assignment_tab()
        self.create_assign_tab()
        self.create_remove_replace_tab()


    # =========================================================
    # VEHICLE FLEET TAB
    # =========================================================

    def create_vehicle_tab(self):

        frame = self.tabs.tab("Vehicle Fleet")

        self.vehicle_table = ctk.CTkScrollableFrame(
            frame,
            fg_color="white",
            corner_radius=10
        )
        self.vehicle_table.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

    # =========================================================
    # ASSIGNMENT HISTORY TAB
    # =========================================================

    def create_assignment_tab(self):

        frame = self.tabs.tab("Battery Assignments")

        self.assignment_table = ctk.CTkScrollableFrame(
            frame,
            fg_color="white",
            corner_radius=10
        )
        self.assignment_table.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

    # =========================================================
    # ASSIGN BATTERY TAB
    # =========================================================

    def create_assign_tab(self):

        frame = self.tabs.tab("Assign Battery")

        form = ctk.CTkFrame(
            frame,
            fg_color="white",
            corner_radius=15
        )
        form.pack(
            padx=40,
            pady=30,
            ipadx=25,
            ipady=20
        )

        ctk.CTkLabel(
            form,
            text="Assign Battery to Vehicle",
            font=("Segoe UI", 20, "bold"),
            text_color="#10233F"
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            pady=(15, 20)
        )

        ctk.CTkLabel(
            form,
            text="Battery ID",
            font=("Segoe UI", 13, "bold")
        ).grid(row=1, column=0, padx=15, pady=10, sticky="w")

        self.battery_id_entry = ctk.CTkEntry(
            form,
            width=260,
            placeholder_text="Enter an existing battery ID"
        )
        self.battery_id_entry.grid(
            row=1, column=1, padx=15, pady=10
        )

        ctk.CTkLabel(
            form,
            text="Vehicle ID",
            font=("Segoe UI", 13, "bold")
        ).grid(row=2, column=0, padx=15, pady=10, sticky="w")

        self.vehicle_id_entry = ctk.CTkEntry(
            form,
            width=260,
            placeholder_text="Enter an existing vehicle ID"
        )
        self.vehicle_id_entry.grid(
            row=2, column=1, padx=15, pady=10
        )

        ctk.CTkLabel(
            form,
            text="Installation Date",
            font=("Segoe UI", 13, "bold")
        ).grid(row=3, column=0, padx=15, pady=10, sticky="w")

        self.installation_entry = ctk.CTkEntry(
            form,
            width=260,
            placeholder_text="YYYY-MM-DD"
        )
        self.installation_entry.grid(
            row=3, column=1, padx=15, pady=10
        )
        self.installation_entry.insert(0, date.today().isoformat())

        self.battery_options_label = ctk.CTkLabel(
            form,
            text="",
            text_color="#64748B",
            wraplength=430,
            justify="left"
        )
        self.battery_options_label.grid(
            row=4,
            column=0,
            columnspan=2,
            padx=15,
            pady=(10, 5)
        )

        ctk.CTkButton(
            form,
            text="Assign Battery",
            width=260,
            height=42,
            font=("Segoe UI", 13, "bold"),
            command=self.assign_battery
        ).grid(
            row=5,
            column=0,
            columnspan=2,
            pady=(20, 15)
        )

    # =========================================================
    # REMOVE / REPLACE BATTERY TAB
    # =========================================================

    def create_remove_replace_tab(self):

        frame = self.tabs.tab("Remove / Replace Battery")

        form = ctk.CTkFrame(
            frame,
            fg_color="white",
            corner_radius=15
        )
        form.pack(
            padx=30,
            pady=25,
            ipadx=20,
            ipady=15
        )

        ctk.CTkLabel(
            form,
            text="Battery Removal & Replacement",
            font=("Segoe UI", 20, "bold"),
            text_color="#10233F"
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            padx=20,
            pady=(15, 20)
        )

        ctk.CTkLabel(
            form,
            text="Active Assignment",
            font=("Segoe UI", 13, "bold")
        ).grid(row=1, column=0, padx=15, pady=10, sticky="w")

        self.active_assignment_menu = ctk.CTkOptionMenu(
            form,
            values=["No active assignments"],
            width=300
        )
        self.active_assignment_menu.grid(
            row=1, column=1, padx=15, pady=10
        )

        ctk.CTkLabel(
            form,
            text="Removal Date",
            font=("Segoe UI", 13, "bold")
        ).grid(row=2, column=0, padx=15, pady=10, sticky="w")

        self.removal_date_entry = ctk.CTkEntry(
            form,
            width=300,
            placeholder_text="YYYY-MM-DD"
        )
        self.removal_date_entry.grid(
            row=2, column=1, padx=15, pady=10
        )
        self.removal_date_entry.insert(0, date.today().isoformat())

        ctk.CTkLabel(
            form,
            text="Replacement Battery ID",
            font=("Segoe UI", 13, "bold")
        ).grid(row=3, column=0, padx=15, pady=10, sticky="w")

        self.replacement_battery_menu = ctk.CTkOptionMenu(
            form,
            values=["No available batteries"],
            width=300
        )
        self.replacement_battery_menu.grid(
            row=3, column=1, padx=15, pady=10
        )

        ctk.CTkLabel(
            form,
            text=(
                "Choose a replacement battery to replace the current one. "
                "Use the Remove button if you only want to remove the battery."
            ),
            font=("Segoe UI", 12),
            text_color="#64748B",
            wraplength=450,
            justify="left"
        ).grid(
            row=4,
            column=0,
            columnspan=2,
            padx=20,
            pady=15
        )

        button_frame = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        button_frame.grid(
            row=5,
            column=0,
            columnspan=2,
            pady=(5, 20)
        )

        ctk.CTkButton(
            button_frame,
            text="Remove Battery",
            width=180,
            height=40,
            fg_color="#B91C1C",
            hover_color="#991B1B",
            command=self.remove_battery
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            button_frame,
            text="Replace Battery",
            width=180,
            height=40,
            command=self.replace_battery
        ).pack(side="left", padx=8)



    # =========================================================
    # TABLE HELPER
    # =========================================================

    def render_table(self, container, headers, records, empty_message):

        for widget in container.winfo_children():
            widget.destroy()

        for col, heading in enumerate(headers):
            ctk.CTkLabel(
                container,
                text=heading,
                font=("Segoe UI", 12, "bold"),
                text_color="#10233F"
            ).grid(
                row=0,
                column=col,
                padx=10,
                pady=12,
                sticky="w"
            )

        if not records:
            ctk.CTkLabel(
                container,
                text=empty_message,
                font=("Segoe UI", 14),
                text_color="#64748B"
            ).grid(
                row=1,
                column=0,
                columnspan=len(headers),
                padx=20,
                pady=30
            )
            return

        for row_index, values in enumerate(records, start=1):
            for col, value in enumerate(values):
                ctk.CTkLabel(
                    container,
                    text="-" if value is None else str(value),
                    font=("Segoe UI", 11),
                    text_color="#334155",
                    anchor="w",
                    wraplength=180
                ).grid(
                    row=row_index,
                    column=col,
                    padx=10,
                    pady=8,
                    sticky="w"
                )

    # =========================================================
    # LOAD VEHICLES
    # =========================================================

    def load_vehicles(self):

        db = None

        try:
            db = get_connection()

            with db.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        v.vehicle_id,
                        v.vehicle_number,
                        v.vehicle_model,
                        v.vehicle_type,
                        v.owner_name,
                        ba.battery_id,
                        b.battery_model,
                        ba.installation_date
                    FROM vehicle AS v
                    LEFT JOIN battery_assignment AS ba
                        ON v.vehicle_id = ba.vehicle_id
                        AND ba.removal_date IS NULL
                    LEFT JOIN battery AS b
                        ON ba.battery_id = b.battery_id
                    ORDER BY v.vehicle_id
                """)

                vehicles = cursor.fetchall()

            headers = [
                "Vehicle ID",
                "Vehicle Number",
                "Model",
                "Type",
                "Owner",
                "Battery ID",
                "Battery Model",
                "Installed"
            ]

            rows = [
                [
                    item["vehicle_id"],
                    item["vehicle_number"],
                    item["vehicle_model"],
                    item["vehicle_type"],
                    item["owner_name"],
                    item["battery_id"] or "Not Assigned",
                    item["battery_model"] or "-",
                    item["installation_date"] or "-"
                ]
                for item in vehicles
            ]

            self.render_table(
                self.vehicle_table,
                headers,
                rows,
                "No vehicles found in the database."
            )

        except Exception as error:
            messagebox.showerror(
                "Vehicle Error",
                f"Could not load vehicles.\n\n{error}",
                parent=self
            )

        finally:
            if db is not None:
                db.close()

    # =========================================================
    # LOAD ASSIGNMENT HISTORY
    # =========================================================

    def load_assignments(self):

        db = None

        try:
            db = get_connection()

            with db.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        ba.assignment_id,
                        ba.battery_id,
                        b.battery_model,
                        ba.vehicle_id,
                        v.vehicle_number,
                        ba.installation_date,
                        ba.removal_date
                    FROM battery_assignment AS ba
                    JOIN battery AS b
                        ON ba.battery_id = b.battery_id
                    JOIN vehicle AS v
                        ON ba.vehicle_id = v.vehicle_id
                    ORDER BY ba.assignment_id DESC
                """)

                assignments = cursor.fetchall()

            headers = [
                "Assignment ID",
                "Battery ID",
                "Battery Model",
                "Vehicle ID",
                "Vehicle Number",
                "Installation",
                "Removal / Status"
            ]

            rows = [
                [
                    item["assignment_id"],
                    item["battery_id"],
                    item["battery_model"],
                    item["vehicle_id"],
                    item["vehicle_number"],
                    item["installation_date"],
                    item["removal_date"] or "Active"
                ]
                for item in assignments
            ]

            self.render_table(
                self.assignment_table,
                headers,
                rows,
                "No battery assignments found."
            )

        except Exception as error:
            messagebox.showerror(
                "Assignment Error",
                f"Could not load assignments.\n\n{error}",
                parent=self
            )

        finally:
            if db is not None:
                db.close()

    # =========================================================
    # LOAD AVAILABLE BATTERY OPTIONS
    # =========================================================

    def load_battery_options(self):

        db = None

        try:
            db = get_connection()

            with db.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        b.battery_id,
                        b.battery_model,
                        b.status
                    FROM battery AS b
                    WHERE NOT EXISTS (
                        SELECT 1
                        FROM battery_assignment AS ba
                        WHERE ba.battery_id = b.battery_id
                          AND ba.removal_date IS NULL
                    )
                    ORDER BY b.battery_id
                """)

                batteries = cursor.fetchall()

            if batteries:
                text = "Batteries without an active assignment: " + ", ".join(
                    f'{item["battery_id"]} ({item["battery_model"]}, '
                    f'{item["status"]})'
                    for item in batteries
                )
            else:
                text = "No unassigned batteries found."

            self.battery_options_label.configure(text=text)

        except Exception as error:
            self.battery_options_label.configure(
                text="Could not load available batteries."
            )
            messagebox.showerror(
                "Battery Error",
                f"Could not load available batteries.\n\n{error}",
                parent=self
            )

        finally:
            if db is not None:
                db.close()

    # =========================================================
    # LOAD REMOVE / REPLACE OPTIONS
    # =========================================================

    def load_remove_replace_options(self):

        db = None

        try:
            db = get_connection()

            with db.cursor() as cursor:

                # Load vehicles that currently have an active battery.
               
                cursor.execute("""
                    SELECT
                        ba.assignment_id,
                        ba.battery_id,
                        ba.installation_date,
                        b.battery_model,
                        v.vehicle_id,
                        v.vehicle_number
                    FROM battery_assignment AS ba
                    JOIN battery AS b
                        ON ba.battery_id = b.battery_id
                    JOIN vehicle AS v
                        ON ba.vehicle_id = v.vehicle_id
                    WHERE ba.removal_date IS NULL
                    ORDER BY ba.assignment_id
                """)

                assignments = cursor.fetchall()

                # Load batteries available for replacement.
                cursor.execute("""
                    SELECT
                        b.battery_id,
                        b.battery_model,
                        b.status
                    FROM battery AS b
                    WHERE b.status NOT IN ('Maintenance', 'Recycling')
                      AND NOT EXISTS (
                          SELECT 1
                          FROM battery_assignment AS ba
                          WHERE ba.battery_id = b.battery_id
                            AND ba.removal_date IS NULL
                      )
                    ORDER BY b.battery_id
                """)

                batteries = cursor.fetchall()

            self.active_assignment_map = {}

            if assignments:
                assignment_options = []

                for item in assignments:
                    label = (
                        f'Assignment {item["assignment_id"]} | '
                        f'Battery {item["battery_id"]} '
                        f'({item["battery_model"]}) | '
                        f'Vehicle {item["vehicle_number"]}'
                    )

                    assignment_options.append(label)
                    self.active_assignment_map[label] = item

                self.active_assignment_menu.configure(
                    values=assignment_options
                )
                self.active_assignment_menu.set(assignment_options[0])

            else:
                self.active_assignment_menu.configure(
                    values=["No active assignments"]
                )
                self.active_assignment_menu.set(
                    "No active assignments"
                )

            self.replacement_battery_map = {}

            if batteries:
                battery_options = []

                for item in batteries:
                    label = (
                        f'ID {item["battery_id"]} | '
                        f'{item["battery_model"]} | '
                        f'{item["status"]}'
                    )

                    battery_options.append(label)
                    self.replacement_battery_map[label] = item

                self.replacement_battery_menu.configure(
                    values=battery_options
                )
                self.replacement_battery_menu.set(battery_options[0])

            else:
                self.replacement_battery_menu.configure(
                    values=["No available batteries"]
                )
                self.replacement_battery_menu.set(
                    "No available batteries"
                )

        except Exception as error:
            messagebox.showerror(
                "Loading Error",
                f"Could not load removal/replacement options.\n\n{error}",
                parent=self
            )

        finally:
            if db is not None:
                db.close()

    # =========================================================
    # ASSIGN BATTERY
    # =========================================================

    def assign_battery(self):

        battery_text = self.battery_id_entry.get().strip()
        vehicle_text = self.vehicle_id_entry.get().strip()
        date_text = self.installation_entry.get().strip()

        if not battery_text or not vehicle_text or not date_text:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in Battery ID, Vehicle ID and Installation Date.",
                parent=self
            )
            return

        try:
            battery_id = int(battery_text)
            vehicle_id = int(vehicle_text)

            if battery_id <= 0 or vehicle_id <= 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Invalid ID",
                "Battery ID and Vehicle ID must be positive whole numbers.",
                parent=self
            )
            return

        try:
            installation_date = datetime.strptime(
                date_text, "%Y-%m-%d"
            ).date()

        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Enter the installation date as YYYY-MM-DD.",
                parent=self
            )
            return

        db = None

        try:
            db = get_connection()

            with db.cursor() as cursor:

                # Check that the battery exists.
                cursor.execute("""
                    SELECT battery_id, status
                    FROM battery
                    WHERE battery_id = %s
                """, (battery_id,))

                battery = cursor.fetchone()

                if battery is None:
                    messagebox.showerror(
                        "Battery Not Found",
                        f"Battery {battery_id} does not exist.",
                        parent=self
                    )
                    return

                # Prevent assigning a battery in maintenance or recycling.
                if battery["status"] in ("Maintenance", "Recycling"):
                    messagebox.showwarning(
                        "Battery Unavailable",
                        f"Battery {battery_id} has status "
                        f"'{battery['status']}' and cannot be assigned.",
                        parent=self
                    )
                    return

                # Check that the vehicle exists.
                cursor.execute("""
                    SELECT vehicle_id
                    FROM vehicle
                    WHERE vehicle_id = %s
                """, (vehicle_id,))

                if cursor.fetchone() is None:
                    messagebox.showerror(
                        "Vehicle Not Found",
                        f"Vehicle {vehicle_id} does not exist.",
                        parent=self
                    )
                    return

                # Lock both existing rows in a consistent order.
                # This helps avoid concurrent assignments through this workflow.
                cursor.execute("""
                    SELECT battery_id
                    FROM battery
                    WHERE battery_id = %s
                    FOR UPDATE
                """, (battery_id,))

                cursor.fetchone()

                cursor.execute("""
                    SELECT vehicle_id
                    FROM vehicle
                    WHERE vehicle_id = %s
                    FOR UPDATE
                """, (vehicle_id,))

                cursor.fetchone()

                # Check whether the battery is already assigned.
                cursor.execute("""
                    SELECT assignment_id
                    FROM battery_assignment
                    WHERE battery_id = %s
                      AND removal_date IS NULL
                """, (battery_id,))

                if cursor.fetchone() is not None:
                    messagebox.showwarning(
                        "Battery Already Assigned",
                        f"Battery {battery_id} already has an active assignment.",
                        parent=self
                    )
                    return

                # Check whether the vehicle already has an active battery.
                cursor.execute("""
                    SELECT assignment_id
                    FROM battery_assignment
                    WHERE vehicle_id = %s
                      AND removal_date IS NULL
                """, (vehicle_id,))

                if cursor.fetchone() is not None:
                    messagebox.showwarning(
                        "Vehicle Already Has Battery",
                        f"Vehicle {vehicle_id} already has an active battery.",
                        parent=self
                    )
                    return

                # PostgreSQL generates assignment_id automatically.
                cursor.execute("""
                    INSERT INTO battery_assignment (
                        battery_id,
                        vehicle_id,
                        installation_date,
                        removal_date
                    )
                    VALUES (%s, %s, %s, NULL)
                    RETURNING assignment_id
                """, (
                    battery_id,
                    vehicle_id,
                    installation_date
                ))

                result = cursor.fetchone()
                assignment_id = result["assignment_id"]

            db.commit()

            messagebox.showinfo(
                "Assignment Successful",
                f"Assignment #{assignment_id} created successfully.\n"
                f"Battery: {battery_id}\n"
                f"Vehicle: {vehicle_id}",
                parent=self
            )

            self.battery_id_entry.delete(0, "end")
            self.vehicle_id_entry.delete(0, "end")
            self.installation_entry.delete(0, "end")
            self.installation_entry.insert(0, date.today().isoformat())

            self.refresh_all()

        except Exception as error:
            if db is not None:
                db.rollback()

            messagebox.showerror(
                "Assignment Error",
                f"Could not assign the battery.\n\n{error}",
                parent=self
            )

        finally:
            if db is not None:
                db.close()

    # =========================================================
    # REMOVE BATTERY
    # =========================================================

    def remove_battery(self):

        selected = self.active_assignment_menu.get()
        removal_text = self.removal_date_entry.get().strip()

        if selected not in self.active_assignment_map:
            messagebox.showwarning(
                "No Active Assignment",
                "Please select an active battery assignment.",
                parent=self
            )
            return

        try:
            removal_date = datetime.strptime(
                removal_text, "%Y-%m-%d"
            ).date()
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Enter the removal date as YYYY-MM-DD.",
                parent=self
            )
            return

        assignment = self.active_assignment_map[selected]
        assignment_id = assignment["assignment_id"]
        installation_date = assignment["installation_date"]

        if removal_date < installation_date:
            messagebox.showwarning(
                "Invalid Date",
                "Removal date cannot be earlier than the installation date.",
                parent=self
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Battery Removal",
            f"Remove battery {assignment['battery_id']} from "
            f"vehicle {assignment['vehicle_number']} on "
            f"{removal_date}?",
            parent=self
        )

        if not confirm:
            return

        db = None

        try:
            db = get_connection()

            with db.cursor() as cursor:
                cursor.execute("""
                    SELECT installation_date, removal_date
                    FROM battery_assignment
                    WHERE assignment_id = %s
                    FOR UPDATE
                """, (assignment_id,))

                current = cursor.fetchone()

                if current is None or current["removal_date"] is not None:
                    db.rollback()
                    messagebox.showwarning(
                        "Assignment Changed",
                        "This assignment is no longer active. Refresh and try again.",
                        parent=self
                    )
                    return

                if removal_date < current["installation_date"]:
                    db.rollback()
                    messagebox.showwarning(
                        "Invalid Date",
                        "Removal date cannot be earlier than installation.",
                        parent=self
                    )
                    return

                cursor.execute("""
                    UPDATE battery_assignment
                    SET removal_date = %s
                    WHERE assignment_id = %s
                      AND removal_date IS NULL
                """, (removal_date, assignment_id))

                if cursor.rowcount != 1:
                    db.rollback()
                    messagebox.showwarning(
                        "Removal Failed",
                        "The assignment could not be updated. Refresh and try again.",
                        parent=self
                    )
                    return

            db.commit()

            messagebox.showinfo(
                "Battery Removed",
                "Battery removal recorded successfully.\n"
                "The assignment history has been preserved.",
                parent=self
            )

            self.refresh_all()

        except Exception as error:
            if db is not None:
                db.rollback()

            messagebox.showerror(
                "Removal Error",
                f"Could not remove the battery.\n\n{error}",
                parent=self
            )

        finally:
            if db is not None:
                db.close()

    # =========================================================
    # REPLACE BATTERY
    # =========================================================

    def replace_battery(self):

        selected_assignment = self.active_assignment_menu.get()
        selected_battery = self.replacement_battery_menu.get()
        removal_text = self.removal_date_entry.get().strip()

        if selected_assignment not in self.active_assignment_map:
            messagebox.showwarning(
                "No Active Assignment",
                "Please select an active battery assignment.",
                parent=self
            )
            return

        if selected_battery not in self.replacement_battery_map:
            messagebox.showwarning(
                "No Replacement Battery",
                "Please select an available replacement battery.",
                parent=self
            )
            return

        try:
            removal_date = datetime.strptime(
                removal_text, "%Y-%m-%d"
            ).date()
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Enter the removal date as YYYY-MM-DD.",
                parent=self
            )
            return

        assignment = self.active_assignment_map[selected_assignment]
        replacement = self.replacement_battery_map[selected_battery]

        assignment_id = assignment["assignment_id"]
        old_battery_id = assignment["battery_id"]
        vehicle_id = assignment["vehicle_id"]
        old_installation_date = assignment["installation_date"]

        new_battery_id = replacement["battery_id"]

        if new_battery_id == old_battery_id:
            messagebox.showwarning(
                "Invalid Replacement",
                "Choose a different battery from the current one.",
                parent=self
            )
            return

        if removal_date < old_installation_date:
            messagebox.showwarning(
                "Invalid Date",
                "Removal date cannot be earlier than the installation date.",
                parent=self
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Battery Replacement",
            f"Remove battery {old_battery_id} from vehicle "
            f"{assignment['vehicle_number']} and install battery "
            f"{new_battery_id} on {removal_date}?",
            parent=self
        )

        if not confirm:
            return

        db = None

        try:
            db = get_connection()

            with db.cursor() as cursor:

                # Lock and verify the existing assignment.
                cursor.execute("""
                    SELECT installation_date, removal_date
                    FROM battery_assignment
                    WHERE assignment_id = %s
                    FOR UPDATE
                """, (assignment_id,))

                current = cursor.fetchone()

                if (
                    current is None
                    or current["removal_date"] is not None
                ):
                    db.rollback()
                    messagebox.showwarning(
                        "Assignment Changed",
                        "The current assignment is no longer active. Refresh and retry.",
                        parent=self
                    )
                    return

                if removal_date < current["installation_date"]:
                    db.rollback()
                    messagebox.showwarning(
                        "Invalid Date",
                        "Removal date cannot be earlier than installation.",
                        parent=self
                    )
                    return

                # Verify that the replacement battery is still available.
                cursor.execute("""
                    SELECT status
                    FROM battery
                    WHERE battery_id = %s
                    FOR UPDATE
                """, (new_battery_id,))

                battery_row = cursor.fetchone()

                if (
                    battery_row is None
                    or battery_row["status"] in ("Maintenance", "Recycling")
                ):
                    db.rollback()
                    messagebox.showwarning(
                        "Battery Unavailable",
                        "The replacement battery is unavailable. Refresh and retry.",
                        parent=self
                    )
                    return

                cursor.execute("""
                    SELECT assignment_id
                    FROM battery_assignment
                    WHERE battery_id = %s
                      AND removal_date IS NULL
                    FOR UPDATE
                """, (new_battery_id,))

                if cursor.fetchone() is not None:
                    db.rollback()
                    messagebox.showwarning(
                        "Battery Already Assigned",
                        "This battery is already assigned to a vehicle.",
                        parent=self
                    )
                    return

                # Close the old assignment.
                cursor.execute("""
                    UPDATE battery_assignment
                    SET removal_date = %s
                    WHERE assignment_id = %s
                      AND removal_date IS NULL
                """, (removal_date, assignment_id))

                if cursor.rowcount != 1:
                    db.rollback()
                    messagebox.showwarning(
                        "Replacement Failed",
                        "Could not close the old assignment. Refresh and retry.",
                        parent=self
                    )
                    return

                # Create the new assignment for the same vehicle.
                cursor.execute("""
                    INSERT INTO battery_assignment
                        (battery_id, vehicle_id, installation_date)
                    VALUES (%s, %s, %s)
                    RETURNING assignment_id
                """, (new_battery_id, vehicle_id, removal_date))

                new_assignment = cursor.fetchone()
                new_assignment_id = new_assignment["assignment_id"]

            db.commit()

            messagebox.showinfo(
                "Battery Replaced",
                f"Old battery {old_battery_id} removed.\n"
                f"New battery {new_battery_id} installed.\n"
                f"New assignment ID: {new_assignment_id}",
                parent=self
            )

            self.refresh_all()

        except Exception as error:
            if db is not None:
                db.rollback()

            messagebox.showerror(
                "Replacement Error",
                f"Could not replace the battery.\n\n{error}",
                parent=self
            )

        finally:
            if db is not None:
                db.close()

    # =========================================================
    # REFRESH
    # =========================================================

   
    def refresh_all(self):

        self.load_vehicles()
        self.load_assignments()
        self.load_battery_options()
        self.load_remove_replace_options()

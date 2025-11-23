import customtkinter as ctk
from database_manager import DatabaseManager
from ui_components import ConnectionFrame
from modern_ui import ModernDashboard

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SQL Server Manager")
        self.geometry("1100x700") # Increased size for new layout

        self.db_manager = DatabaseManager()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.connection_frame = ConnectionFrame(self, self.attempt_connection)
        self.dashboard_frame = None

        self.show_connection_screen()

    def show_connection_screen(self):
        if self.dashboard_frame:
            self.dashboard_frame.grid_forget()
        self.connection_frame.grid(row=0, column=0, sticky="nsew")

    def show_dashboard(self):
        self.connection_frame.grid_forget()
        # Use ModernDashboard
        self.dashboard_frame = ModernDashboard(self, self.db_manager)
        self.dashboard_frame.grid(row=0, column=0, sticky="nsew")

    def attempt_connection(self, server, auth_type, username, password):
        success, message = self.db_manager.connect(server, auth_type, username, password)
        
        if success:
            self.connection_frame.set_status("Connected!", is_error=False)
            self.after(500, self.show_dashboard)
        else:
            self.connection_frame.set_status(f"Connection failed: {message}", is_error=True)

    def on_closing(self):
        self.db_manager.close()
        self.destroy()

if __name__ == "__main__":
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")
    app = App()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()

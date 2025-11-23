
import customtkinter as ctk
from tkinter import ttk
import os
from PIL import Image

class SidebarButton(ctk.CTkButton):
    def __init__(self, master, text, command, icon_name=None):
        super().__init__(master, text=text, command=command, 
                         fg_color="transparent", text_color=("gray10", "gray90"), 
                         hover_color=("gray70", "gray30"), anchor="w", height=40, font=("Roboto", 14))
        self.pack(fill="x", padx=10, pady=5)

class Sidebar(ctk.CTkFrame):
    def __init__(self, master, callback):
        super().__init__(master, width=200, corner_radius=0)
        self.callback = callback
        
        self.logo_label = ctk.CTkLabel(self, text="SQL Manager", font=("Roboto", 20, "bold"))
        self.logo_label.pack(padx=20, pady=20)

        self.btn_home = SidebarButton(self, text="Home", command=lambda: callback("Home"))
        self.btn_backup = SidebarButton(self, text="Backup", command=lambda: callback("Backup"))
        self.btn_restore = SidebarButton(self, text="Restore", command=lambda: callback("Restore"))
        self.btn_undo = SidebarButton(self, text="Undo", command=lambda: callback("Undo"))
        self.btn_utilities = SidebarButton(self, text="Utilities", command=lambda: callback("Utilities"))

class RightPanel(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, width=200, corner_radius=0, fg_color=("gray95", "gray10"))
        
        self.label_support = ctk.CTkLabel(self, text="Support", font=("Roboto", 16, "bold"), anchor="w")
        self.label_support.pack(fill="x", padx=10, pady=(20, 10))
        
        self.btn_check_updates = ctk.CTkButton(self, text="Check for Updates", fg_color="transparent", text_color=("gray10", "gray90"), anchor="w")
        self.btn_check_updates.pack(fill="x", padx=10, pady=2)
        
        self.btn_docs = ctk.CTkButton(self, text="Documentation", fg_color="transparent", text_color=("gray10", "gray90"), anchor="w")
        self.btn_docs.pack(fill="x", padx=10, pady=2)

class PlaceholderView(ctk.CTkFrame):
    def __init__(self, master, title):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        self.label = ctk.CTkLabel(self, text=title, font=("Roboto", 24))
        self.label.pack(expand=True)

class PerfectLawBackupWindow(ctk.CTkToplevel):
    def __init__(self, master, db_manager):
        super().__init__(master)
        self.db_manager = db_manager
        self.title("Universal Backup for Perfect Law")
        self.geometry("900x600")
        
        # Header
        self.header = ctk.CTkFrame(self, height=80, corner_radius=0, fg_color="#1f4e79") # Dark blue
        self.header.pack(fill="x")
        
        self.label_header = ctk.CTkLabel(self.header, text="Where should the Universal Backup be saved?", 
                                         font=("Roboto", 20, "bold"), text_color="white")
        self.label_header.pack(pady=25)
        
        # Main Content
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Type Selection Buttons
        self.type_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        self.type_frame.pack(fill="x", pady=(0, 20))
        
        self.btn_sql = ctk.CTkButton(self.type_frame, text="in SQL Server", width=200, height=40,
                                     fg_color="#1f4e79", hover_color="#163a5c", border_width=2, border_color="white")
        self.btn_sql.pack(side="left", padx=(200, 10), expand=True) # Approximate centering
        
        self.btn_sqlite = ctk.CTkButton(self.type_frame, text="in Sqlite", width=200, height=40,
                                        fg_color="white", text_color="black", hover_color="#f0f0f0", border_width=1, border_color="gray")
        self.btn_sqlite.pack(side="left", padx=(10, 200), expand=True)
        
        # Form
        self.form_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        self.form_frame.pack(fill="x", pady=10)
        
        # Authentication
        self.auth_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        self.auth_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(self.auth_frame, text="Authentication:", width=120, anchor="w").pack(side="left")
        self.auth_var = ctk.StringVar(value="Integrated")
        ctk.CTkRadioButton(self.auth_frame, text="Integrated", variable=self.auth_var, value="Integrated").pack(side="left", padx=10)
        ctk.CTkRadioButton(self.auth_frame, text="Credential", variable=self.auth_var, value="Credential").pack(side="left", padx=10)
        
        # Server Name
        self.server_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        self.server_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(self.server_frame, text="Server Name:", width=120, anchor="w").pack(side="left")
        self.entry_server = ctk.CTkEntry(self.server_frame)
        self.entry_server.pack(side="left", fill="x", expand=True)
        self.entry_server.insert(0, "(local)")
        
        # Database
        self.db_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        self.db_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(self.db_frame, text="Database:", width=120, anchor="w").pack(side="left")
        self.entry_db = ctk.CTkComboBox(self.db_frame, values=["ZZZ - F9FAF73B - 2025-11-22 @ 16.04.49.2991 - PerfectLaw - FIRM"])
        self.entry_db.pack(side="left", fill="x", expand=True)
        self.entry_db.set("ZZZ - F9FAF73B - 2025-11-22 @ 16.04.49.2991 - PerfectLaw - FIRM")
        
        # Log Area
        self.log_frame = ctk.CTkFrame(self.content, fg_color="black", corner_radius=0)
        self.log_frame.pack(fill="both", expand=True, pady=20)
        
        self.log_text = ctk.CTkTextbox(self.log_frame, fg_color="black", text_color="#00ff00", font=("Consolas", 12))
        self.log_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.log("Log Initialized")
        
        # Footer
        self.footer = ctk.CTkFrame(self, height=50, corner_radius=0, fg_color="white")
        self.footer.pack(fill="x", side="bottom")
        
        self.btn_next = ctk.CTkButton(self.footer, text="Next >", width=100, command=self.run_backup)
        self.btn_next.pack(side="right", padx=20, pady=10)

    def log(self, message):
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp} INF] {message}\n")
        self.log_text.see("end")
        self.update()

    def run_backup(self):
        db_name = self.entry_db.get()
        if not db_name:
            self.log("Error: Database name is required.")
            return
            
        self.log(f"Starting backup process for: {db_name}...")
        self.btn_next.configure(state="disabled")
        
        # Logic: Create DB and run script
        # We assume script.sql is in the current directory
        script_file = "script.sql"
        script_content = None
        
        if os.path.exists(script_file):
            try:
                # Try utf-16 first as it's common for SSMS generated scripts
                with open(script_file, 'r', encoding='utf-16') as f:
                    script_content = f.read()
            except:
                try:
                    with open(script_file, 'r', encoding='utf-8') as f:
                        script_content = f.read()
                except Exception as e:
                    self.log(f"Error reading script.sql: {e}")
                    self.btn_next.configure(state="normal")
                    return
        else:
             self.log("Warning: script.sql not found. Creating empty DB.")

        self.log("Creating database and executing script...")
        
        # Run in a separate thread to avoid freezing UI? 
        # For simplicity, run synchronously but with updates (already handled in db_manager somewhat, but UI freezes)
        # Ideally threading, but let's keep it simple for now as per previous pattern.
        
        success, message = self.db_manager.create_database(db_name, script_content)
        
        if success:
            self.log("Success: Database created and script executed.")
            self.log(message)
        else:
            self.log(f"Error: {message}")
            
        self.btn_next.configure(state="normal")

class BackupView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        self.label_title = ctk.CTkLabel(self.header_frame, text="Universal Backup", font=("Roboto", 24, "bold"))
        self.label_title.pack(anchor="w")
        
        self.label_subtitle = ctk.CTkLabel(self.header_frame, text="142 apps support Universal Backup as of Thursday, November 6. Request another.", 
                                           font=("Roboto", 12), text_color="gray60")
        self.label_subtitle.pack(anchor="w")
        
        # Search
        self.entry_search = ctk.CTkEntry(self, placeholder_text="Search...")
        self.entry_search.pack(fill="x", padx=20, pady=(0, 10))
        
        # List Area
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Items
        self.add_item("Universal Backup for Clio Manage", "Bronze")
        self.add_item("Universal Backup for Perfect Law", "Bronze", icon_color="#8B4513", command=self.open_perfect_law) # Brownish for Perfect Law
        self.add_item("Universal Backup for Abacus Accounting", "Silver")
        self.add_item("Universal Backup for Abacus Law", "Silver")
        self.add_item("Universal Backup for ACT! CRM", "Bronze")
        self.add_item("Universal Backup for ActionStep", "Bronze")
        self.add_item("Universal Backup for Aderant Total Office", "Bronze")

    def add_item(self, title, badge_type, icon_color="gray50", command=None):
        item_frame = ctk.CTkFrame(self.scroll_frame, fg_color=("white", "gray20"), corner_radius=6)
        item_frame.pack(fill="x", pady=5)
        
        # Bind click to frame and children
        if command:
            item_frame.bind("<Button-1>", lambda e: command())
        
        # Icon Placeholder
        icon = ctk.CTkFrame(item_frame, width=40, height=40, corner_radius=20, fg_color=icon_color)
        icon.pack(side="left", padx=10, pady=10)
        if command: icon.bind("<Button-1>", lambda e: command())
        
        # Title
        label = ctk.CTkLabel(item_frame, text=title, font=("Roboto", 14))
        label.pack(side="left", padx=10)
        if command: label.bind("<Button-1>", lambda e: command())
        
        # Badge
        badge_color = "#CD7F32" if badge_type == "Bronze" else "#C0C0C0"
        if badge_type == "Gold": badge_color = "#FFD700"
        
        badge = ctk.CTkLabel(item_frame, text=badge_type, fg_color=badge_color, text_color="white", 
                             corner_radius=10, width=60, height=24)
        badge.pack(side="right", padx=10)
        if command: badge.bind("<Button-1>", lambda e: command())

    def open_perfect_law(self):
        # Find db_manager from ModernDashboard (grandparent)
        # self (BackupView) -> content_area -> ModernDashboard
        dashboard = self.master.master
        if hasattr(dashboard, 'db_manager'):
            PerfectLawBackupWindow(self, dashboard.db_manager)
        else:
            print("Error: Could not find db_manager")

class ModernDashboard(ctk.CTkFrame):
    def __init__(self, master, db_manager):
        super().__init__(master)
        self.db_manager = db_manager
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.sidebar = Sidebar(self, self.change_view)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        self.content_area = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content_area.grid(row=0, column=1, sticky="nsew")
        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(0, weight=1)
        
        self.right_panel = RightPanel(self)
        self.right_panel.grid(row=0, column=2, sticky="nsew")
        
        self.views = {}
        self.current_view = None
        

        # Initialize Views
        self.views["Backup"] = BackupView(self.content_area)
        self.views["Restore"] = PlaceholderView(self.content_area, "Restore Feature Coming Soon")
        self.views["Undo"] = PlaceholderView(self.content_area, "Undo Feature Coming Soon")
        self.views["Utilities"] = PlaceholderView(self.content_area, "Utilities")
        
        # We defer HomeView creation to avoid circular imports if possible, 
        # or we can import it inside the method if needed.
        # But since ui_components imports modern_ui, we might have a circular import if we import HomeView at top level.
        # Let's handle it dynamically.
        
        self.change_view("Home")

    def change_view(self, view_name):
        if self.current_view:
            self.current_view.pack_forget()
        
        if view_name == "Home":
            if "Home" not in self.views:
                # Lazy load HomeView to avoid circular import issues if they exist
                # Actually, we can't import HomeView here easily if it's in ui_components which imports this file.
                # We should probably move HomeView to a separate file or pass the class in.
                # For now, let's assume we can get it from the master or pass it in.
                # Better approach: Refactor HomeView to be in a separate file or this file.
                # Let's try to import it inside the function (runtime import).
                from ui_components import HomeView
                self.views["Home"] = HomeView(self.content_area, self.db_manager)
            
            self.current_view = self.views["Home"]
            self.current_view.pack(expand=True, fill="both", padx=20, pady=20)
            
        elif view_name in self.views:
            self.current_view = self.views[view_name]
            self.current_view.pack(expand=True, fill="both", padx=20, pady=20)

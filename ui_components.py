
import customtkinter as ctk
from migration_manager import MigrationManager
from tkinter import ttk, filedialog
import os
from modern_ui import ModernDashboard

class ConnectionFrame(ctk.CTkFrame):
    def __init__(self, master, connect_callback):
        super().__init__(master)
        self.connect_callback = connect_callback

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)

        # Title
        self.label_title = ctk.CTkLabel(self, text="Connect to SQL Server", font=("Roboto", 20, "bold"))
        self.label_title.grid(row=0, column=0, columnspan=2, pady=20, padx=20)

        # Server Name
        self.label_server = ctk.CTkLabel(self, text="Server Name:")
        self.label_server.grid(row=1, column=0, sticky="e", padx=10, pady=10)
        self.entry_server = ctk.CTkEntry(self, placeholder_text="e.g., localhost or (local)")
        self.entry_server.grid(row=1, column=1, sticky="ew", padx=10, pady=10)
        self.entry_server.insert(0, "(local)")

        # Authentication Type
        self.label_auth = ctk.CTkLabel(self, text="Authentication:")
        self.label_auth.grid(row=2, column=0, sticky="e", padx=10, pady=10)
        self.option_auth = ctk.CTkOptionMenu(self, values=["Windows Authentication", "SQL Server Authentication"], command=self.toggle_auth_fields)
        self.option_auth.grid(row=2, column=1, sticky="ew", padx=10, pady=10)

        # Username (Hidden by default for Windows Auth)
        self.label_user = ctk.CTkLabel(self, text="Username:")
        self.entry_user = ctk.CTkEntry(self)

        # Password (Hidden by default for Windows Auth)
        self.label_pass = ctk.CTkLabel(self, text="Password:")
        self.entry_pass = ctk.CTkEntry(self, show="*")

        # Connect Button
        self.btn_connect = ctk.CTkButton(self, text="Connect", command=self.on_connect)
        self.btn_connect.grid(row=5, column=0, columnspan=2, pady=20, padx=20)

        # Status Label
        self.label_status = ctk.CTkLabel(self, text="", text_color="red")
        self.label_status.grid(row=6, column=0, columnspan=2, pady=5)

    def toggle_auth_fields(self, choice):
        if choice == "SQL Server Authentication":
            self.label_user.grid(row=3, column=0, sticky="e", padx=10, pady=10)
            self.entry_user.grid(row=3, column=1, sticky="ew", padx=10, pady=10)
            self.label_pass.grid(row=4, column=0, sticky="e", padx=10, pady=10)
            self.entry_pass.grid(row=4, column=1, sticky="ew", padx=10, pady=10)
        else:
            self.label_user.grid_forget()
            self.entry_user.grid_forget()
            self.label_pass.grid_forget()
            self.entry_pass.grid_forget()

    def on_connect(self):
        server = self.entry_server.get()
        auth_type = self.option_auth.get()
        username = self.entry_user.get()
        password = self.entry_pass.get()
        
        self.label_status.configure(text="Connecting...", text_color="orange")
        self.update()
        
        self.connect_callback(server, auth_type, username, password)

    def set_status(self, message, is_error=True):
        color = "red" if is_error else "green"
        self.label_status.configure(text=message, text_color=color)

class HomeView(ctk.CTkFrame):
    def __init__(self, master, db_manager):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        self.db_manager = db_manager

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1) 

        # Top Control Panel
        self.control_panel = ctk.CTkFrame(self)
        self.control_panel.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        
        # Create DB Section
        self.label_new_db = ctk.CTkLabel(self.control_panel, text="New Database:")
        self.label_new_db.pack(side="left", padx=5)
        self.entry_new_db = ctk.CTkEntry(self.control_panel, placeholder_text="DB Name")
        self.entry_new_db.pack(side="left", padx=5)
        self.btn_create_db = ctk.CTkButton(self.control_panel, text="Create", width=60, command=self.create_database)
        self.btn_create_db.pack(side="left", padx=5)
        
        # Script Selection UI Removed
        # Automatically use 'script.sql' if present.

        self.btn_migrate = ctk.CTkButton(self.control_panel, text="Migrate Data", width=100, command=self.open_migration_window)
        self.btn_migrate.pack(side="left", padx=5)

        # Select DB Section
        self.label_select_db = ctk.CTkLabel(self.control_panel, text="Select DB:")
        self.label_select_db.pack(side="left", padx=10)
        self.option_db = ctk.CTkOptionMenu(self.control_panel, values=[])
        self.option_db.pack(side="left", padx=5)
        
        # Query Section
        self.entry_query = ctk.CTkEntry(self.control_panel, placeholder_text="SELECT * FROM ...", width=300)
        self.entry_query.pack(side="left", padx=10)
        self.btn_run_query = ctk.CTkButton(self.control_panel, text="Run Query", width=80, command=self.run_query)
        self.btn_run_query.pack(side="left", padx=5)

        # Data View Area (Treeview)
        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.grid(row=1, column=0, sticky="nsew", padx=0, pady=10)
        
        # Scrollbars
        self.tree_scroll_y = ttk.Scrollbar(self.tree_frame, orient="vertical")
        self.tree_scroll_y.pack(side="right", fill="y")
        self.tree_scroll_x = ttk.Scrollbar(self.tree_frame, orient="horizontal")
        self.tree_scroll_x.pack(side="bottom", fill="x")

        self.tree = ttk.Treeview(self.tree_frame, yscrollcommand=self.tree_scroll_y.set, xscrollcommand=self.tree_scroll_x.set)
        self.tree.pack(expand=True, fill="both")
        
        self.tree_scroll_y.config(command=self.tree.yview)
        self.tree_scroll_x.config(command=self.tree.xview)

        # Status Bar
        self.label_status = ctk.CTkLabel(self, text="Ready", anchor="w")
        self.label_status.grid(row=2, column=0, sticky="ew", padx=0, pady=5)

        self.refresh_db_list()

    def open_migration_window(self):
        MigrationWindow(self, self.db_manager)

    def refresh_db_list(self):
        dbs = self.db_manager.get_databases()
        if dbs:
            self.option_db.configure(values=dbs)
            self.option_db.set(dbs[0])
        else:
            self.option_db.configure(values=["No DBs"])

    def create_database(self):
        db_name = self.entry_new_db.get()
        if not db_name:
            self.label_status.configure(text="Please enter a database name.", text_color="red")
            return

        script_content = None
        # Automatically look for script.sql in the current directory
        script_file = "script.sql"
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
                    self.label_status.configure(text=f"Error reading script.sql: {e}", text_color="red")
                    return
        else:
             self.label_status.configure(text="Warning: script.sql not found. Creating empty DB.", text_color="orange")
             self.update()

        self.label_status.configure(text="Creating database...", text_color="orange")
        self.update()

        success, message = self.db_manager.create_database(db_name, script_content)
        if success:
            self.label_status.configure(text=message, text_color="green")
            self.refresh_db_list()
            self.entry_new_db.delete(0, "end")
        else:
            self.label_status.configure(text=f"Error: {message}", text_color="red")

    def run_query(self):
        db_name = self.option_db.get()
        query = self.entry_query.get()
        
        if not query:
             self.label_status.configure(text="Please enter a query.", text_color="red")
             return

        columns, data = self.db_manager.execute_query(db_name, query)
        
        if columns is None:
             self.label_status.configure(text=data, text_color="orange" if "Error" in data else "green")
             return

        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = columns
        self.tree["show"] = "headings"

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        for row in data:
            self.tree.insert("", "end", values=row)

        self.label_status.configure(text=f"Query executed. {len(data)} rows returned.", text_color="green")

class MigrationWindow(ctk.CTkToplevel):
    def __init__(self, master, db_manager):
        super().__init__(master)
        self.title("Data Migration Wizard")
        self.geometry("600x500")
        self.db_manager = db_manager
        self.migration_manager = MigrationManager(db_manager)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        self.label_header = ctk.CTkLabel(self, text="Migrate Data", font=("Roboto", 18, "bold"))
        self.label_header.grid(row=0, column=0, pady=10)

        # Content Area
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.content_frame.grid_columnconfigure(1, weight=1)

        # Step 1: Setup
        self.label_source = ctk.CTkLabel(self.content_frame, text="Source Database:")
        self.label_source.grid(row=0, column=0, sticky="e", padx=10, pady=10)
        self.option_source = ctk.CTkOptionMenu(self.content_frame, values=self.db_manager.get_databases())
        self.option_source.grid(row=0, column=1, sticky="ew", padx=10, pady=10)

        self.label_target = ctk.CTkLabel(self.content_frame, text="Target Database (New):")
        self.label_target.grid(row=1, column=0, sticky="e", padx=10, pady=10)
        self.entry_target = ctk.CTkEntry(self.content_frame, placeholder_text="New DB Name")
        self.entry_target.grid(row=1, column=1, sticky="ew", padx=10, pady=10)

        # Step 2: Table Selection
        self.label_tables = ctk.CTkLabel(self.content_frame, text="Tables to Migrate:")
        self.label_tables.grid(row=2, column=0, sticky="nw", padx=10, pady=10)
        
        self.scrollable_frame = ctk.CTkScrollableFrame(self.content_frame, height=200)
        self.scrollable_frame.grid(row=2, column=1, sticky="nsew", padx=10, pady=10)
        self.content_frame.grid_rowconfigure(2, weight=1)

        self.check_vars = {} 
        self.entry_vars = {} 

        self.btn_load_tables = ctk.CTkButton(self.content_frame, text="Load Tables", command=self.load_tables)
        self.btn_load_tables.grid(row=3, column=1, sticky="e", padx=10, pady=5)

        # Progress
        self.progress_bar = ctk.CTkProgressBar(self)
        self.progress_bar.grid(row=2, column=0, sticky="ew", padx=20, pady=5)
        self.progress_bar.set(0)
        
        self.label_status = ctk.CTkLabel(self, text="Ready")
        self.label_status.grid(row=3, column=0, pady=5)

        # Footer Buttons
        self.btn_start = ctk.CTkButton(self, text="Start Migration", command=self.start_migration, state="disabled")
        self.btn_start.grid(row=4, column=0, pady=20)

    def load_tables(self):
        source_db = self.option_source.get()
        if not source_db:
            return
        
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.check_vars.clear()
        self.entry_vars.clear()

        tables = self.migration_manager.get_tables(source_db)
        
        for i, table in enumerate(tables):
            var = ctk.BooleanVar(value=True)
            self.check_vars[table] = var
            chk = ctk.CTkCheckBox(self.scrollable_frame, text=table, variable=var)
            chk.grid(row=i, column=0, sticky="w", padx=5, pady=2)
            
            target_var = ctk.StringVar(value=table)
            self.entry_vars[table] = target_var
            entry = ctk.CTkEntry(self.scrollable_frame, textvariable=target_var, width=150)
            entry.grid(row=i, column=1, sticky="e", padx=5, pady=2)

        self.btn_start.configure(state="normal")
        self.label_status.configure(text=f"Loaded {len(tables)} tables.")

    def start_migration(self):
        source_db = self.option_source.get()
        target_db = self.entry_target.get()
        
        if not target_db:
            self.label_status.configure(text="Please enter a target database name.", text_color="red")
            return

        self.label_status.configure(text="Creating target database...", text_color="orange")
        self.update()
        success, msg = self.db_manager.create_database(target_db)
        if not success:
            self.label_status.configure(text=f"Error: {msg}", text_color="red")
            return

        mapping = {}
        for table, var in self.check_vars.items():
            if var.get():
                mapping[table] = self.entry_vars[table].get()

        self.btn_start.configure(state="disabled")
        self.migration_manager.run_migration(source_db, target_db, mapping, self.update_progress)
        self.btn_start.configure(state="normal")

    def update_progress(self, message, current, total):
        self.label_status.configure(text=message, text_color="blue")
        if total > 0:
            self.progress_bar.set(current / total)
        self.update()

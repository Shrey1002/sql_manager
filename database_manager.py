
import pyodbc

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.cursor = None
        self.server = None
        self.username = None
        self.password = None
        self.auth_type = None

    def connect(self, server, auth_type, username=None, password=None):
        self.server = server
        self.auth_type = auth_type
        self.username = username
        self.password = password

        driver = '{ODBC Driver 17 for SQL Server}'
        
        try:
            if auth_type == "Windows Authentication":
                conn_str = f'DRIVER={driver};SERVER={server};Trusted_Connection=yes;'
            else:
                conn_str = f'DRIVER={driver};SERVER={server};UID={username};PWD={password};'

            self.connection = pyodbc.connect(conn_str, autocommit=True)
            self.cursor = self.connection.cursor()
            return True, "Connected successfully."
        except Exception as e:
            return False, str(e)

    def get_databases(self):
        if not self.cursor:
            return []
        try:
            self.cursor.execute("SELECT name FROM sys.databases WHERE name NOT IN ('master', 'tempdb', 'model', 'msdb')")
            return [row[0] for row in self.cursor.fetchall()]
        except Exception as e:
            print(f"Error fetching databases: {e}")
            return []

    def create_database(self, db_name, init_script=None):
        if not self.cursor:
            return False, "Not connected."
        try:
            # Sanitize db_name to prevent injection (basic check)
            # Allow alphanumeric and underscores
            import re
            # Sanitize db_name to prevent injection (basic check)
            # Allow alphanumeric and underscores
            import re
            # User requested to remove this check to allow for complex names.
            # if not re.match(r'^[a-zA-Z0-9_]+$', db_name):
            #      return False, "Invalid database name. Use alphanumeric characters and underscores only."
            
            # Ensure db_name is bracketed if it contains special chars, or just always bracket it for safety in SQL
            # But we pass it as string. Let's wrap it in brackets for the SQL command.
            safe_db_name = f"[{db_name}]" if not db_name.startswith("[") else db_name
            
            self.cursor.execute(f"CREATE DATABASE {safe_db_name}")
            
            if init_script:
                # Smart Replacement:
                # Try to find the original database name from the script's CREATE DATABASE statement
                # Regex to capture name in brackets: CREATE DATABASE [Name]
                # We use dotall to handle potential newlines, though usually it's on one line.
                original_db_match = re.search(r'CREATE\s+DATABASE\s+\[(.*?)\]', init_script, re.IGNORECASE)
                if not original_db_match:
                     # Try without brackets
                     original_db_match = re.search(r'CREATE\s+DATABASE\s+([a-zA-Z0-9_]+)', init_script, re.IGNORECASE)
                
                if original_db_match:
                    original_db_name = original_db_match.group(1)
                    if original_db_name:
                        print(f"Detected original DB name in script: {original_db_name}")
                        # Replace [OriginalName] with [NewName]
                        # Escape the original name for regex replacement to handle special chars like brackets inside (unlikely but safe)
                        # Actually, string replace is safer for exact literal match.
                        init_script = init_script.replace(f"[{original_db_name}]", f"[{db_name}]")
                        
                        # Also try to replace unbracketed version if it's a simple name, 
                        # but for complex names like "ZZZ - ...", they are always bracketed in SQL.
                        # If the original name was simple, it might appear unbracketed.
                        if re.match(r'^[a-zA-Z0-9_]+$', original_db_name):
                             # Use regex to replace word boundary to avoid partial matches.
                             # We also allow matching if followed by an underscore (e.g. Name_log)
                             # because SQL Server scripts often use Name_log for log files.
                             # \b matches between \w and \W. _ is \w. So \b does NOT match before _.
                             # We use lookahead (?=\b|_) to match if end of word OR followed by underscore.
                             init_script = re.sub(r'\b' + re.escape(original_db_name) + r'(?=\b|_)', db_name, init_script)

                # Split script by GO commands
                commands = re.split(r'^\s*GO\s*$', init_script, flags=re.MULTILINE | re.IGNORECASE)
                
                self.cursor.execute(f"USE {safe_db_name}")
                for cmd in commands:
                    if cmd.strip():
                        # Filter out CREATE DATABASE and USE statements
                        # Use re.search to find it anywhere in the block (e.g. after comments)
                        if re.search(r'CREATE\s+DATABASE', cmd, re.IGNORECASE):
                            print("Skipping CREATE DATABASE command from script.")
                            continue
                        if re.search(r'^\s*USE\s+', cmd, re.IGNORECASE | re.MULTILINE):
                             # USE might be at start of line
                            print(f"Skipping USE command from script.")
                            continue
                            
                        try:
                            self.cursor.execute(cmd)
                        except Exception as e:
                            print(f"Error executing script block: {e}")
                            # Don't return False immediately, try to continue with other blocks?
                            # The user said "it should directly run all the commands".
                            # If one fails (e.g. due to dependency), others might still work or it might be critical.
                            # Usually in SSMS, it continues or stops on error.
                            # Let's log and continue for now, or return error at end?
                            # Returning error stops the whole process.
                            # Let's return error to be safe, as subsequent commands likely depend on this one.
                            return False, f"Database created, but script error: {e}"
                            
            return True, f"Database '{db_name}' created successfully."
        except Exception as e:
            return False, str(e)

    def execute_query(self, db_name, query):
        if not self.connection:
            return None, "Not connected."
        try:
            # Switch context to the selected database
            self.cursor.execute(f"USE {db_name}")
            self.cursor.execute(query)
            
            if self.cursor.description:
                columns = [column[0] for column in self.cursor.description]
                results = self.cursor.fetchall()
                # Convert rows to list of lists for easier handling
                data = [list(row) for row in results]
                return columns, data
            else:
                return None, "Query executed successfully (no results)."
        except Exception as e:
            return None, str(e)

    def close(self):
        if self.connection:
            self.connection.close()

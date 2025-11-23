import pyodbc

class MigrationManager:
    def __init__(self, db_manager):
        self.db_manager = db_manager

    def get_tables(self, db_name):
        """Fetches a list of tables from the specified database."""
        query = "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE'"
        columns, data = self.db_manager.execute_query(db_name, query)
        if data:
            return [row[0] for row in data]
        return []

    def get_table_schema(self, db_name, table_name):
        """Fetches column definitions for a table."""
        query = f"""
        SELECT COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH, IS_NULLABLE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = '{table_name}'
        ORDER BY ORDINAL_POSITION
        """
        columns, data = self.db_manager.execute_query(db_name, query)
        return data

    def create_table_in_target(self, target_db, table_name, schema):
        """Creates a table in the target database based on the source schema."""
        columns_def = []
        for col in schema:
            col_name = col[0]
            data_type = col[1]
            max_len = col[2]
            is_nullable = col[3]
            
            type_str = f"{data_type}"
            if data_type in ['varchar', 'nvarchar', 'char', 'nchar']:
                length = str(max_len) if max_len != -1 else 'MAX'
                type_str += f"({length})"
            
            null_str = "NULL" if is_nullable == 'YES' else "NOT NULL"
            columns_def.append(f"[{col_name}] {type_str} {null_str}")
        
        create_query = f"CREATE TABLE [{table_name}] ({', '.join(columns_def)})"
        
        # Execute in target DB context
        # We use execute_query which switches context
        self.db_manager.execute_query(target_db, create_query)

    def copy_data(self, source_db, target_db, source_table, target_table, columns):
        """Copies data from source table to target table using INSERT INTO ... SELECT."""
        # Assuming both DBs are on the same server, we can use cross-database queries.
        # INSERT INTO TargetDB.dbo.TargetTable (Col1, Col2) SELECT Col1, Col2 FROM SourceDB.dbo.SourceTable
        
        col_names = [f"[{col}]" for col in columns]
        col_str = ", ".join(col_names)
        
        query = f"""
        INSERT INTO [{target_db}].[dbo].[{target_table}] ({col_str})
        SELECT {col_str} FROM [{source_db}].[dbo].[{source_table}]
        """
        
        # Execute from anywhere, but let's run it from master or source
        # execute_query switches to the first arg, so we can just run it on source_db
        self.db_manager.execute_query(source_db, query)

    def run_migration(self, source_db, target_db, table_mapping, progress_callback=None):
        """
        Runs the migration process.
        table_mapping: dict of {source_table_name: target_table_name}
        """
        total_tables = len(table_mapping)
        processed = 0
        
        for src_table, tgt_table in table_mapping.items():
            if progress_callback:
                progress_callback(f"Migrating {src_table} to {tgt_table}...", processed, total_tables)
            
            try:
                # 1. Get Schema
                schema = self.get_table_schema(source_db, src_table)
                if not schema:
                    print(f"Skipping {src_table}: No schema found.")
                    continue

                # 2. Create Table in Target
                # First check if it exists? For now, assume new DB or handle error if exists
                try:
                    self.create_table_in_target(target_db, tgt_table, schema)
                except Exception as e:
                    print(f"Table {tgt_table} might already exist or error: {e}")

                # 3. Copy Data
                col_names = [row[0] for row in schema]
                self.copy_data(source_db, target_db, src_table, tgt_table, col_names)
                
            except Exception as e:
                if progress_callback:
                    progress_callback(f"Error migrating {src_table}: {e}", processed, total_tables)
            
            processed += 1
        
        if progress_callback:
            progress_callback("Migration Complete.", total_tables, total_tables)

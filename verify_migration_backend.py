
import unittest
from database_manager import DatabaseManager
from migration_manager import MigrationManager
import time

class TestMigration(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseManager()
        # Connect to local instance - assuming Windows Auth and default instance
        # Adjust if needed based on environment
        self.db.connect("(local)", "Windows Authentication")
        self.migration = MigrationManager(self.db)
        
        self.source_db = "TestMigrationSource"
        self.target_db = "TestMigrationTarget"
        
        # Cleanup
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.source_db}")
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.target_db}")
        
        # Setup Source
        self.db.create_database(self.source_db)
        self.db.execute_query(self.source_db, "CREATE TABLE Users (ID int, Name varchar(50))")
        self.db.execute_query(self.source_db, "INSERT INTO Users VALUES (1, 'Alice'), (2, 'Bob')")

    def test_migration(self):
        print("Starting migration test...")
        
        # 1. Create Target DB
        self.db.create_database(self.target_db)
        
        # 2. Run Migration
        mapping = {"Users": "Clients"} # Rename table
        self.migration.run_migration(self.source_db, self.target_db, mapping, print)
        
        # 3. Verify
        cols, data = self.db.execute_query(self.target_db, "SELECT * FROM Clients ORDER BY ID")
        
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0][1], 'Alice')
        self.assertEqual(data[1][1], 'Bob')
        print("Verification successful!")

    def tearDown(self):
        # Cleanup
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.source_db}")
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.target_db}")
        self.db.close()

if __name__ == '__main__':
    unittest.main()

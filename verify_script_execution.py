
import unittest
import os
from database_manager import DatabaseManager

class TestScriptExecution(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseManager()
        self.db.connect("(local)", "Windows Authentication")
        self.test_db = "TestScriptDB"
        self.script_file = "test_script.sql"
        
        # Cleanup
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.test_db}")
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

        # Create dummy script
        with open(self.script_file, "w") as f:
            f.write("""
            CREATE TABLE Table1 (ID int);
            GO
            CREATE TABLE Table2 (ID int);
            GO
            INSERT INTO Table1 VALUES (1);
            """)

    def test_create_db_with_script(self):
        print("Testing DB creation with script...")
        
        with open(self.script_file, "r") as f:
            script_content = f.read()
            
        success, msg = self.db.create_database(self.test_db, script_content)
        self.assertTrue(success, f"Failed to create DB: {msg}")
        
        # Verify tables exist
        cols, data = self.db.execute_query(self.test_db, "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE='BASE TABLE'")
        tables = [row[0] for row in data]
        self.assertIn("Table1", tables)
        self.assertIn("Table2", tables)
        
        # Verify data
        cols, data = self.db.execute_query(self.test_db, "SELECT * FROM Table1")
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0][0], 1)
        
        print("Verification successful!")

    def tearDown(self):
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.test_db}")
        self.db.close()
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

if __name__ == '__main__':
    unittest.main()

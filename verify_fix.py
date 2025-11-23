
import unittest
import os
from database_manager import DatabaseManager

class TestFix(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseManager()
        self.db.connect("(local)", "Windows Authentication")
        self.test_db = "FixTestDB"
        self.script_file = "fix_test_script.sql"
        
        # Cleanup
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.test_db}")
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

        # Create dummy script with comments and complex name
        with open(self.script_file, "w") as f:
            f.write("""
            USE [master]
            GO
            /****** Object:  Database [ZZZ - Complex Name - 2025]    Script Date: 11/22/2025 ******/
            CREATE DATABASE [ZZZ - Complex Name - 2025]
            GO
            USE [ZZZ - Complex Name - 2025]
            GO
            CREATE TABLE FixTable (ID int);
            GO
            INSERT INTO [ZZZ - Complex Name - 2025].[dbo].[FixTable] VALUES (999);
            """)

    def test_fix_execution(self):
        print("Testing fix with complex script...")
        
        with open(self.script_file, "r") as f:
            script_content = f.read()
            
        # Create "FixTestDB" using script
        success, msg = self.db.create_database(self.test_db, script_content)
        self.assertTrue(success, f"Failed to create DB: {msg}")
        
        # Verify FixTable exists in FixTestDB
        cols, data = self.db.execute_query(self.test_db, "SELECT * FROM FixTable")
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0][0], 999)
        
        print("Verification successful! Script executed correctly.")

    def tearDown(self):
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.test_db}")
        self.db.close()
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

if __name__ == '__main__':
    unittest.main()

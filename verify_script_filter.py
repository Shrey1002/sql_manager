
import unittest
import os
from database_manager import DatabaseManager

class TestScriptFilter(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseManager()
        self.db.connect("(local)", "Windows Authentication")
        self.test_db = "TestFilterDB"
        self.script_file = "test_filter_script.sql"
        
        # Cleanup
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.test_db}")
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

        # Create dummy script with conflicting commands
        with open(self.script_file, "w") as f:
            f.write("""
            USE [master]
            GO
            CREATE DATABASE [SomeOtherDB] ON PRIMARY (NAME = N'SomeFile', FILENAME = N'Z:\\InvalidPath.mdf')
            GO
            CREATE TABLE ValidTable (ID int);
            GO
            INSERT INTO ValidTable VALUES (1);
            """)

    def test_create_db_with_conflicting_script(self):
        print("Testing DB creation with conflicting script...")
        
        with open(self.script_file, "r") as f:
            script_content = f.read()
            
        # This should succeed now because conflicting commands are skipped
        success, msg = self.db.create_database(self.test_db, script_content)
        self.assertTrue(success, f"Failed to create DB: {msg}")
        
        # Verify ValidTable exists in the NEW db (not master or SomeOtherDB)
        cols, data = self.db.execute_query(self.test_db, "SELECT * FROM ValidTable")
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

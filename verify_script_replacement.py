
import unittest
import os
from database_manager import DatabaseManager

class TestScriptReplacement(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseManager()
        self.db.connect("(local)", "Windows Authentication")
        self.test_db = "TestReplacementDB"
        self.script_file = "test_replacement_script.sql"
        
        # Cleanup
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.test_db}")
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

        # Create dummy script with original DB name
        # This simulates a script generated from "OldDB"
        with open(self.script_file, "w") as f:
            f.write("""
            USE [master]
            GO
            CREATE DATABASE [OldDB]
            GO
            USE [OldDB]
            GO
            CREATE TABLE Table1 (ID int);
            GO
            -- This insert uses the full name, which should be replaced
            INSERT INTO [OldDB].[dbo].[Table1] VALUES (100);
            """)

    def test_create_db_with_replacement(self):
        print("Testing DB creation with name replacement...")
        
        with open(self.script_file, "r") as f:
            script_content = f.read()
            
        # Create "TestReplacementDB" using script from "OldDB"
        success, msg = self.db.create_database(self.test_db, script_content)
        self.assertTrue(success, f"Failed to create DB: {msg}")
        
        # Verify Table1 exists in TestReplacementDB
        cols, data = self.db.execute_query(self.test_db, "SELECT * FROM Table1")
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0][0], 100)
        
        print("Verification successful!")

    def tearDown(self):
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.test_db}")
        self.db.close()
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

if __name__ == '__main__':
    unittest.main()

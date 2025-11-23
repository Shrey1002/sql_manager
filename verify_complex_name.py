
import unittest
import os
from database_manager import DatabaseManager

class TestComplexName(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseManager()
        self.db.connect("(local)", "Windows Authentication")
        self.test_db = "Complex - Test DB"
        self.script_file = "complex_script.sql"
        
        # Cleanup
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS [{self.test_db}]")
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

        # Create dummy script
        with open(self.script_file, "w") as f:
            f.write("""
            CREATE DATABASE [UM_test]
            GO
            USE [UM_test]
            GO
            CREATE TABLE ComplexTable (ID int);
            """)

    def test_complex_creation(self):
        print(f"Testing creation of DB: '{self.test_db}'...")
        
        with open(self.script_file, "r") as f:
            script_content = f.read()
            
        success, msg = self.db.create_database(self.test_db, script_content)
        self.assertTrue(success, f"Failed to create DB: {msg}")
        
        # Verify DB exists
        cols, data = self.db.execute_query("master", f"SELECT name FROM sys.databases WHERE name = '{self.test_db}'")
        self.assertEqual(len(data), 1)
        
        # Verify Table exists in Complex DB
        # Note: execute_query might need bracketed name if it doesn't handle it internally?
        # Looking at execute_query implementation (I recall it takes db_name and does USE {db_name})
        # If execute_query uses f"USE {db_name}", it might fail if I pass "Complex - Test DB" without brackets.
        # Let's check if execute_query handles it or if I need to pass bracketed name.
        # Usually better to pass bracketed name to execute_query if the name is complex.
        
        cols, data = self.db.execute_query(f"[{self.test_db}]", "SELECT * FROM ComplexTable")
        self.assertIsNotNone(data)
        
        print("Verification successful! Complex DB created.")

    def tearDown(self):
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS [{self.test_db}]")
        self.db.close()
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

if __name__ == '__main__':
    unittest.main()

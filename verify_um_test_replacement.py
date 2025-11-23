
import unittest
import os
import re
from database_manager import DatabaseManager

class TestUMTestReplacement(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseManager()
        self.db.connect("(local)", "Windows Authentication")
        self.test_db = "NewDBName"
        self.script_file = "um_test_script.sql"
        
        # Cleanup
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.test_db}")
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

        # Create dummy script mimicking the user's script
        with open(self.script_file, "w") as f:
            f.write("""
            USE [master]
            GO
            /****** Object:  Database [UM_test]    Script Date: 2025-11-22 8:58:20 AM ******/
            CREATE DATABASE [UM_test]
             CONTAINMENT = NONE
             ON  PRIMARY 
            ( NAME = N'UM_test', FILENAME = N'C:\\Program Files\\Microsoft SQL Server\\MSSQL16.MSSQLSERVER\\MSSQL\\DATA\\UM_test.mdf' , SIZE = 25239552KB , MAXSIZE = UNLIMITED, FILEGROWTH = 65536KB )
             LOG ON 
            ( NAME = N'UM_test_log', FILENAME = N'C:\\Program Files\\Microsoft SQL Server\\MSSQL16.MSSQLSERVER\\MSSQL\\DATA\\UM_test_log.ldf' , SIZE = 4530176KB , MAXSIZE = 2048GB , FILEGROWTH = 65536KB )
             WITH CATALOG_COLLATION = DATABASE_DEFAULT, LEDGER = OFF
            GO
            ALTER DATABASE [UM_test] SET COMPATIBILITY_LEVEL = 160
            GO
            USE [UM_test]
            GO
            CREATE TABLE TestTable (ID int);
            """)

    def test_replacement(self):
        print("Testing replacement of UM_test with NewDBName...")
        
        with open(self.script_file, "r") as f:
            script_content = f.read()
            
        # We can't easily check the executed SQL directly without mocking, 
        # but we can check if the DB was created and if the file names were likely correct (implicit success).
        # Actually, we can inspect the script content transformation if we expose a method, 
        # but here we test the end-to-end execution.
        
        success, msg = self.db.create_database(self.test_db, script_content)
        self.assertTrue(success, f"Failed to create DB: {msg}")
        
        # Verify DB exists
        cols, data = self.db.execute_query("master", f"SELECT name FROM sys.databases WHERE name = '{self.test_db}'")
        self.assertEqual(len(data), 1)
        
        # Verify TestTable exists in NewDBName
        cols, data = self.db.execute_query(self.test_db, "SELECT * FROM TestTable")
        self.assertIsNotNone(data) # Should be empty list, not None/Error
        
        # Verify physical file names (optional but good)
        # SELECT physical_name FROM sys.master_files WHERE database_id = DB_ID('NewDBName')
        cols, files = self.db.execute_query("master", f"SELECT physical_name FROM sys.master_files WHERE database_id = DB_ID('{self.test_db}')")
        print("Created files:", files)
        # We expect NewDBName.mdf and NewDBName_log.ldf (or similar, depending on replacement)
        # If replacement worked: UM_test.mdf -> NewDBName.mdf
        # UM_test_log.ldf -> NewDBName_log.ldf
        
        mdf_found = any("NewDBName.mdf" in row[0] for row in files)
        ldf_found = any("NewDBName_log.ldf" in row[0] for row in files)
        
        self.assertTrue(mdf_found, "MDF file name not replaced correctly")
        self.assertTrue(ldf_found, "LDF file name not replaced correctly (suffix issue?)")

        print("Verification successful! Script executed and names replaced correctly.")

    def tearDown(self):
        self.db.execute_query("master", f"DROP DATABASE IF EXISTS {self.test_db}")
        self.db.close()
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

if __name__ == '__main__':
    unittest.main()

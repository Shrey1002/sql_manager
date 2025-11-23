
import unittest
from unittest.mock import MagicMock, patch
import customtkinter as ctk
import os
from ui_components import HomeView

class TestAutoScriptExecution(unittest.TestCase):
    def setUp(self):
        self.app = ctk.CTk()
        self.db_manager = MagicMock()
        self.db_manager.get_databases.return_value = []
        self.db_manager.create_database.return_value = (True, "Success")
        
        self.script_file = "script.sql"
        with open(self.script_file, "w") as f:
            f.write("CREATE TABLE AutoTest (ID int);")

    def test_auto_script_loading(self):
        print("Testing auto-loading of script.sql...")
        
        # Instantiate HomeView
        home_view = HomeView(self.app, self.db_manager)
        
        # Set DB name
        home_view.entry_new_db.insert(0, "AutoTestDB")
        
        # Trigger create_database
        home_view.create_database()
        
        # Verify db_manager.create_database was called with script content
        self.db_manager.create_database.assert_called_once()
        args = self.db_manager.create_database.call_args[0]
        
        db_name = args[0]
        script_content = args[1]
        
        self.assertEqual(db_name, "AutoTestDB")
        self.assertEqual(script_content, "CREATE TABLE AutoTest (ID int);")
        print("Verification successful: script.sql was automatically loaded and passed to create_database.")

    def tearDown(self):
        self.app.destroy()
        if os.path.exists(self.script_file):
            os.remove(self.script_file)

if __name__ == '__main__':
    unittest.main()

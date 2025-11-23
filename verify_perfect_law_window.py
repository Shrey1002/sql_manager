
import customtkinter as ctk
import unittest
from unittest.mock import MagicMock
from modern_ui import PerfectLawBackupWindow

class TestPerfectLawWindow(unittest.TestCase):
    def setUp(self):
        self.root = ctk.CTk()
        self.mock_db_manager = MagicMock()
        self.mock_db_manager.create_database.return_value = (True, "Mock Success")
        
        self.window = PerfectLawBackupWindow(self.root, self.mock_db_manager)
        self.root.update()

    def test_window_elements(self):
        print("Testing PerfectLawBackupWindow elements...")
        
        # Check Title
        self.assertEqual(self.window.title(), "Universal Backup for Perfect Law")
        
        # Check Header
        self.assertEqual(self.window.label_header.cget("text"), "Where should the Universal Backup be saved?")
        
        # Check Buttons
        self.assertTrue(self.window.btn_sql.winfo_exists())
        self.assertTrue(self.window.btn_sqlite.winfo_exists())
        
        # Check Form Fields
        self.assertEqual(self.window.entry_server.get(), "(local)")
        self.assertEqual(self.window.entry_db.get(), "ZZZ - F9FAF73B - 2025-11-22 @ 16.04.49.2991 - PerfectLaw - FIRM")
        
        # Check Log
        self.assertTrue(self.window.log_text.winfo_exists())
        
        # Check Next Button
        self.assertTrue(self.window.btn_next.winfo_exists())
        
        print("UI elements verified.")

    def test_execution_flow(self):
        print("Testing execution flow...")
        
        # Simulate clicking Next
        self.window.run_backup()
        
        # Check if create_database was called with correct args
        # Note: run_backup reads script.sql from disk. We should mock open or ensure script.sql exists.
        # Since we have script.sql in the directory, it should work.
        # If script.sql is not found, it calls create_database(name, None).
        
        # Verify db_manager.create_database was called
        self.mock_db_manager.create_database.assert_called_once()
        
        # Verify log update
        log_content = self.window.log_text.get("1.0", "end")
        self.assertIn("Starting backup process", log_content)
        self.assertIn("Success", log_content)
        
        print("Execution flow verified.")

    def tearDown(self):
        self.window.destroy()
        self.root.destroy()

if __name__ == '__main__':
    unittest.main()

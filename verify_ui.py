
import unittest
import customtkinter as ctk
from database_manager import DatabaseManager
from modern_ui import ModernDashboard
from ui_components import HomeView

class TestModernUI(unittest.TestCase):
    def setUp(self):
        self.app = ctk.CTk()
        self.db_manager = DatabaseManager()

    def test_instantiation(self):
        print("Testing ModernDashboard instantiation...")
        try:
            dashboard = ModernDashboard(self.app, self.db_manager)
            self.assertIsInstance(dashboard, ModernDashboard)
            print("ModernDashboard instantiated successfully.")
            
            # Check if HomeView is loaded by default
            self.assertIsInstance(dashboard.current_view, HomeView)
            print("HomeView loaded successfully.")
            
            # Test switching views
            dashboard.change_view("Backup")
            self.assertNotIsInstance(dashboard.current_view, HomeView)
            print("Switched to Backup view successfully.")
            
        except Exception as e:
            self.fail(f"Instantiation failed: {e}")

    def tearDown(self):
        self.app.destroy()

if __name__ == '__main__':
    unittest.main()

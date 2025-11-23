
import customtkinter as ctk
import unittest
from modern_ui import BackupView

class TestBackupUI(unittest.TestCase):
    def setUp(self):
        self.root = ctk.CTk()
        self.backup_view = BackupView(self.root)
        self.backup_view.pack()
        self.root.update()

    def test_backup_view_elements(self):
        print("Testing BackupView elements...")
        
        # Check Title
        title_label = self.backup_view.label_title
        self.assertEqual(title_label.cget("text"), "Universal Backup")
        
        # Check Search
        search_entry = self.backup_view.entry_search
        self.assertTrue(search_entry.winfo_exists())
        
        # Check Items in ScrollFrame
        # We need to traverse children of scroll_frame
        # scroll_frame is a CTkScrollableFrame, its content is in ._parent_canvas or similar internal structure, 
        # but usually .winfo_children() on the frame itself might work if it's a direct container, 
        # or we check the internal frame.
        # For CTkScrollableFrame, the content is in ._parent_frame (or we can just check children of the widget itself if it exposes them).
        # Actually, CTkScrollableFrame exposes .winfo_children() as the children of the scrollable part? No.
        # Let's try to find the labels by text recursively.
        
        found_perfect_law = False
        found_bronze = False
        
        # Helper to find widget by text
        def find_text(widget, text):
            if isinstance(widget, ctk.CTkLabel):
                if widget.cget("text") == text:
                    return True
            for child in widget.winfo_children():
                if find_text(child, text):
                    return True
            return False

        found_perfect_law = find_text(self.backup_view, "Universal Backup for Perfect Law")
        self.assertTrue(found_perfect_law, "Perfect Law item not found")
        
        # Check for Bronze badge (at least one)
        found_bronze = find_text(self.backup_view, "Bronze")
        self.assertTrue(found_bronze, "Bronze badge not found")

        print("Verification successful! Backup UI elements present.")

    def tearDown(self):
        self.root.destroy()

if __name__ == '__main__':
    unittest.main()

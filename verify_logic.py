from database_manager import DatabaseManager
import sys

def verify():
    print("Starting Verification...")
    db = DatabaseManager()
    
    # 1. Test Connection
    print("\n[1] Testing Connection...")
    # Try connecting to local instance with Windows Auth
    success, msg = db.connect("(local)", "Windows Authentication")
    if not success:
        print(f"FAIL: Could not connect to (local). Trying 'localhost'...")
        success, msg = db.connect("localhost", "Windows Authentication")
    
    if success:
        print(f"PASS: Connected. ({msg})")
    else:
        print(f"FAIL: Connection failed. {msg}")
        # If connection fails, we can't proceed
        return

    # 2. Test Create Database
    print("\n[2] Testing Create Database...")
    test_db_name = "TestDB_AutoVerify"
    # Clean up if exists (best effort)
    try:
        db.execute_query("master", f"DROP DATABASE IF EXISTS {test_db_name}")
    except:
        pass

    success, msg = db.create_database(test_db_name)
    if success:
        print(f"PASS: Database '{test_db_name}' created.")
    else:
        print(f"FAIL: Could not create database. {msg}")

    # 3. Test Read Data (and implicit context switch)
    print("\n[3] Testing Read Data...")
    # Create a table in the new DB
    create_table_query = "CREATE TABLE Users (ID int, Name varchar(50)); INSERT INTO Users VALUES (1, 'Alice'), (2, 'Bob');"
    db.execute_query(test_db_name, create_table_query)
    
    # Query it back
    cols, data = db.execute_query(test_db_name, "SELECT * FROM Users")
    if cols and len(data) == 2:
        print(f"PASS: Read {len(data)} rows from Users table.")
        print(f"      Columns: {cols}")
        print(f"      Data: {data}")
    else:
        print(f"FAIL: Could not read data. Result: {data}")

    # Cleanup
    print("\n[Cleanup] Dropping test database...")
    db.execute_query("master", f"DROP DATABASE {test_db_name}")
    db.close()
    print("\nVerification Complete.")

if __name__ == "__main__":
    verify()

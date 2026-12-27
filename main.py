
from app.database.db_manager import create_table
from file_monitor import start_monitor


def main():
    print("=" * 45)
    print(" RANSOMWARE DETECTION AND RESPONSE SYSTEM ")
    print("=" * 45)

    print("\nInitializing database...")
    create_table()
    print("Database initialized successfully!")

    print("\nStarting file monitoring...")
    start_monitor()


if __name__ == "__main__":
    main()

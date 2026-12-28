
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database import get_connection


def inspect_database():
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    table_name,
                    column_name,
                    data_type
                FROM information_schema.columns
                WHERE table_schema = 'public'
                ORDER BY table_name, ordinal_position;
            """)

            rows = cur.fetchall()

            if not rows:
                print("No tables or columns found.")
                return

            current_table = None

            for row in rows:
                # Supports both dictionary and tuple-style rows
                if isinstance(row, dict):
                    table_name = row["table_name"]
                    column_name = row["column_name"]
                    data_type = row["data_type"]
                else:
                    table_name, column_name, data_type = row

                if table_name != current_table:
                    current_table = table_name
                    print(f"\nTABLE: {table_name}")

                print(f"  - {column_name}: {data_type}")

    finally:
        conn.close()


if __name__ == "__main__":
    inspect_database()

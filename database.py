
import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        dbname=os.getenv("DB_NAME", "BatteryAssetLifecycleDB"),
        connect_timeout=5,
        row_factory=dict_row
    )


def test_connection():
    try:
        with get_connection() as db:
            with db.cursor() as cursor:
                cursor.execute("SELECT 1 AS result")
                return cursor.fetchone()["result"] == 1
    except Exception as error:
        print("Database connection error:", error)
        return False


def get_dashboard_data():
    with get_connection() as db:
        with db.cursor() as cursor:

            cursor.execute("SELECT COUNT(*) AS total FROM battery")
            total = cursor.fetchone()["total"]

            cursor.execute(
                "SELECT COUNT(*) AS active FROM battery WHERE status = 'Active'"
            )
            active = cursor.fetchone()["active"]

            cursor.execute(
                "SELECT COUNT(*) AS maintenance FROM battery WHERE status = 'Maintenance'"
            )
            maintenance = cursor.fetchone()["maintenance"]

            cursor.execute(
                "SELECT COUNT(*) AS recycling FROM battery WHERE status = 'Recycling'"
            )
            recycling = cursor.fetchone()["recycling"]

            cursor.execute(
                "SELECT COUNT(*) AS second_life FROM battery WHERE status = 'Second-Life'"
            )
            second_life = cursor.fetchone()["second_life"]

            cursor.execute("""
                SELECT
                    COUNT(*) FILTER (WHERE soh >= 80) AS healthy,
                    COUNT(*) FILTER (
                        WHERE soh >= 60 AND soh < 80
                    ) AS maintenance_health,
                    COUNT(*) FILTER (
                        WHERE soh >= 40 AND soh < 60
                    ) AS second_life_health,
                    COUNT(*) FILTER (WHERE soh < 40) AS recycling_health
                FROM battery_health
            """)
            health = cursor.fetchone()

            cursor.execute("""
                SELECT b.battery_id AS "Battery_ID",
                       b.battery_model AS "Battery_Model",
                       h.soh AS "SOH",
                       h.temperature AS "Temperature"
                FROM battery b
                JOIN battery_health h
                    ON b.battery_id = h.battery_id
                WHERE h.soh < 80 OR h.temperature > 40
                ORDER BY h.soh ASC
                LIMIT 6
            """)
            alerts = cursor.fetchall()

    return {
        "total": total,
        "active": active,
        "maintenance": maintenance,
        "recycling": recycling,
        "second_life": second_life,
        "healthy": health["healthy"] or 0,
        "maintenance_health": health["maintenance_health"] or 0,
        "second_life_health": health["second_life_health"] or 0,
        "recycling_health": health["recycling_health"] or 0,
        "alerts": alerts
    }

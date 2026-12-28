
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database import get_connection

app = FastAPI(
    title="EV Battery Asset & Lifecycle Management API",
    version="1.0.0",
    description="Read-only API for the existing battery lifecycle database."
)

# Allow the local React development server to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "EV Battery Lifecycle API is running",
        "docs": "/docs",
    }


@app.get("/api/health")
def api_health():
    """Check whether the existing PostgreSQL database is reachable."""
    conn = None

    try:
        conn = get_connection()

        with conn.cursor() as cur:
            cur.execute("SELECT 1 AS database_connected")
            result = cur.fetchone()

        if isinstance(result, dict):
            connected = result["database_connected"] == 1
        else:
            connected = result[0] == 1

        return {
            "api": "ok",
            "database": "connected" if connected else "unavailable",
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed. Check the existing local configuration."
        )

    finally:
        if conn is not None:
            conn.close()


@app.get("/api/dashboard")
def dashboard_summary():
    """Read summary metrics from existing tables."""
    conn = None

    try:
        conn = get_connection()

        with conn.cursor() as cur:
            cur.execute("""
                SELECT COUNT(*) AS total_batteries
                FROM battery;
            """)
            battery_row = cur.fetchone()

            cur.execute("""
                SELECT COUNT(*) AS total_vehicles
                FROM vehicle;
            """)
            vehicle_row = cur.fetchone()

            cur.execute("""
                SELECT
                    status,
                    COUNT(*) AS total
                FROM battery
                GROUP BY status
                ORDER BY status;
            """)
            battery_status_rows = cur.fetchall()

            cur.execute("""
                SELECT
                    COUNT(*) AS total_records,
                    ROUND(AVG(soh), 2) AS average_soh,
                    ROUND(AVG(temperature), 2) AS average_temperature
                FROM battery_health;
            """)
            health_row = cur.fetchone()

            cur.execute("""
                SELECT
                    COUNT(*) AS total_records,
                    COALESCE(SUM(cost), 0) AS total_maintenance_cost
                FROM maintenance;
            """)
            maintenance_row = cur.fetchone()

        def value(row, key, index):
            if isinstance(row, dict):
                return row[key]
            return row[index]

        return {
            "source": "postgresql",
            "total_batteries": value(
                battery_row, "total_batteries", 0
            ),
            "total_vehicles": value(
                vehicle_row, "total_vehicles", 0
            ),
            "battery_status": [
                {
                    "status": value(row, "status", 0),
                    "count": value(row, "total", 1),
                }
                for row in battery_status_rows
            ],
            "health": {
                "record_count": value(
                    health_row, "total_records", 0
                ),
                "average_soh": value(
                    health_row, "average_soh", 1
                ),
                "average_temperature": value(
                    health_row, "average_temperature", 2
                ),
            },
            "maintenance": {
                "record_count": value(
                    maintenance_row, "total_records", 0
                ),
                "total_cost": value(
                    maintenance_row, "total_maintenance_cost", 1
                ),
            },
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve dashboard data. Check the backend terminal."
        )

    finally:
        if conn is not None:
            conn.close()

@app.get("/api/health-trends")
def health_trends():
    """Return daily average battery health from PostgreSQL."""
    conn = None

    try:
        conn = get_connection()

        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    DATE(recorded_at) AS recorded_date,
                    ROUND(AVG(soh), 2) AS average_soh,
                    ROUND(AVG(temperature), 2) AS average_temperature
                FROM battery_health
                GROUP BY DATE(recorded_at)
                ORDER BY DATE(recorded_at);
            """)

            rows = cur.fetchall()

        def value(row, key, index):
            if isinstance(row, dict):
                return row[key]
            return row[index]

        return {
            "source": "postgresql",
            "trends": [
                {
                    "date": value(row, "recorded_date", 0).isoformat(),
                    "average_soh": float(value(row, "average_soh", 1))
                    if value(row, "average_soh", 1) is not None
                    else None,
                    "average_temperature": float(
                        value(row, "average_temperature", 2)
                    )
                    if value(row, "average_temperature", 2) is not None
                    else None,
                }
                for row in rows
            ],
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve health trends. Check the backend terminal."
        )

    finally:
        if conn is not None:
            conn.close()

# Battery Asset & Lifecycle Management System

A Python-based desktop application for managing electric-vehicle (EV)
battery assets and tracking their lifecycle. The project uses
**CustomTkinter** for its desktop interface and **PostgreSQL** for
persistent data storage.

The repository also contains a small **FastAPI read-only backend** that
exposes selected data from the same PostgreSQL database.

## Features

The desktop application provides the following sections:

-   **Dashboard** --- overview of battery records and lifecycle status.
-   **Battery Management** --- browse, search, inspect battery records,
    and view lifecycle recommendations.
-   **Battery Health** --- review state-of-health (SOH) readings and
    health classifications.
-   **Maintenance** --- view maintenance records and add maintenance
    entries.
-   **Vehicle Management** --- manage vehicle records and battery
    assignments, including removal and replacement workflows.
-   **Reports** --- view management-level battery lifecycle summaries
    and charts.
-   **Audit Log** --- review recorded system activity.
-   **Health Trends** --- visualize battery health readings over time.
-   **Cost Analysis** --- review lifecycle-related maintenance and
    replacement cost information.

### SOH-based lifecycle guidance

The application uses these SOH bands in its health classification and
lifecycle guidance:

  State of Health (SOH)   Classification / guidance
  ----------------------- ------------------------------------------------------
  80% and above           Healthy / suitable for further active-use assessment
  60% to below 80%        Maintenance review
  40% to below 60%        Second-life review
  Below 40%               Recycling review

These are the project's implemented decision bands. They should be
treated as application guidance, not as a substitute for manufacturer
specifications, certified battery testing, or safety procedures.

## Technology Stack

-   **Python**
-   **CustomTkinter** --- desktop GUI
-   **PostgreSQL** --- relational database
-   **Psycopg 3** --- PostgreSQL connectivity
-   **python-dotenv** --- environment-variable configuration
-   **Matplotlib** --- charts and trend visualizations
-   **FastAPI** --- optional read-only HTTP API
-   **Uvicorn** --- ASGI server for running the API

## Project Structure

``` text
Battery_Lifecycle_Project/
├── app.py                  # Desktop application entry point
├── login.py                # Login screen
├── dashboard.py            # Dashboard view
├── battery.py              # Battery asset management
├── health.py               # Battery health and SOH classification
├── maintenance.py          # Maintenance records
├── vehicle.py              # Vehicle and battery assignment workflows
├── reports.py              # Reports and charts
├── audit.py                # Audit log view and logging helper
├── health_trends.py        # Health trend visualizations
├── cost_analysis.py        # Cost analysis
├── database.py             # PostgreSQL connection and dashboard queries
├── backend/
│   ├── main.py             # FastAPI read-only API
│   └── inspect_db.py       # PostgreSQL schema inspection utility
├── .env.example            # Create locally; do not commit real credentials
├── .gitignore
└── README.md
```

`vehicle_backup.py`, if retained in the repository, is a backup copy and
is not the main vehicle module imported by `app.py`.

## Prerequisites

-   Python 3.10 or later recommended.
-   PostgreSQL installed and running.
-   A PostgreSQL database with the tables and columns expected by the
    application.
-   Git (optional, for cloning the repository).

> **Database note:** The repository contains application code but does
> not currently include a complete SQL schema or seed-data script. The
> database must be created and populated separately with the schema
> expected by the Python modules before the application can operate
> fully.

## Setup

### 1. Clone the repository

``` bash
git clone https://github.com/parthsonawane97/Battery_Lifecycle_Project.git
cd Battery_Lifecycle_Project
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

``` powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

``` bash
python -m pip install --upgrade pip
pip install customtkinter "psycopg[binary]" python-dotenv matplotlib fastapi uvicorn
```

### 4. Configure PostgreSQL credentials

Create a local file named `.env` in the project root:

``` env
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_local_postgresql_password
DB_NAME=BatteryAssetLifecycleDB
```

Replace the example values with your local PostgreSQL configuration.

**Never commit your real `.env` file or database password.** The
`.gitignore` file excludes `.env` files.

### 5. Prepare the database

Create the database and tables required by the application, then load
suitable data. The application queries tables including `battery`,
`battery_health`, `vehicle`, `maintenance`, and other system-related
tables.

The repository currently does not provide a complete database
creation/seed script. A database with only the database name configured
is not sufficient; the required tables, columns, relationships, and
initial records must also exist.

### 6. Run the desktop application

From the project root:

``` bash
python app.py
```

### 7. Run the optional FastAPI backend

The backend exposes read-only endpoints over the existing PostgreSQL
database.

``` bash
uvicorn backend.main:app --reload
```

When running locally, the API documentation is available at:

``` text
http://127.0.0.1:8000/docs
```

Available endpoints:

  -----------------------------------------------------------------------
  Method                  Endpoint                Purpose
  ----------------------- ----------------------- -----------------------
  GET                     `/`                     API status message

  GET                     `/api/health`           API and database
                                                  connectivity check

  GET                     `/api/dashboard`        Battery, vehicle,
                                                  health and maintenance
                                                  summary

  GET                     `/api/health-trends`    Daily average SOH and
                                                  temperature trends
  -----------------------------------------------------------------------

The API's CORS configuration currently permits local development origins
`http://localhost:5173` and `http://127.0.0.1:5173`.

## Configuration and Security

-   Keep database credentials in a local `.env` file.
-   Do not commit passwords, production connection strings, database
    dumps, or private user data.
-   Use a dedicated PostgreSQL user with only the permissions the
    application needs.
-   The included FastAPI service is described in the code as read-only;
    it provides GET endpoints.
-   Review authentication and password-storage implementation before
    deploying this project for real users or exposing it to a network.

## Current Limitations

-   A complete database schema and sample-data setup script are not
    included in the repository at present.
-   The application requires a separately configured PostgreSQL
    database.
-   The FastAPI backend exposes selected read-only data; it is not a
    replacement for the desktop application's full functionality.
-   The SOH thresholds are rule-based classifications rather than a
    predictive battery-life model.

## Future Improvements

Potential areas for future development:

-   Add versioned SQL schema and database initialization scripts.
-   Provide safe sample data for a reproducible local demo.
-   Add automated tests for database operations and lifecycle
    classification.
-   Improve configuration validation and error handling.
-   Expand API coverage and add appropriate authentication before any
    network deployment.
-   Add more detailed lifecycle analytics and visualizations.

## Contributing

Suggestions, bug reports, and improvements are welcome. For substantial
changes, open an issue first to discuss the proposed update.

## License

No license has been added yet. Unless a license is added, the
repository's default copyright restrictions apply; reuse and
redistribution are not automatically permitted.

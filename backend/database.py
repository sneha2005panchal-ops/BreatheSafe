import sqlite3
from datetime import datetime, timezone
from pathlib import Path

# Points to BreathSafe/database/breathsafe.db no matter where you run Python from
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "breathsafe.db"


def utc_now_iso() -> str:
    """Return current UTC time as a standard text timestamp."""
    return datetime.now(timezone.utc).isoformat()


def get_connection() -> sqlite3.Connection:
    """Open the SQLite database file and let us access columns by name."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Run SQL CREATE TABLE commands to build the 4 tables once."""
    with get_connection() as conn:
        # TABLE 1: Every local MQ-135 reading sent by the ESP32 (for graphs)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sensor_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                mq135_raw INTEGER NOT NULL,
                oled_status TEXT NOT NULL,
                buzzer_active INTEGER NOT NULL,
                is_simulated INTEGER NOT NULL DEFAULT 0,
                recorded_at TEXT NOT NULL
            )
            """
        )

        # TABLE 2: Every external CPCB station reading (kept separate from local MQ-135)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cpcb_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                station_name TEXT NOT NULL,
                pm25 REAL,
                pm10 REAL,
                aqi REAL,
                source_timestamp TEXT,
                freshness_status TEXT NOT NULL,
                is_simulated INTEGER NOT NULL DEFAULT 0,
                fetched_at TEXT NOT NULL
            )
            """
        )

        # TABLE 3: History of WARNING / CRITICAL alerts
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                severity TEXT NOT NULL,
                source TEXT NOT NULL,
                message TEXT NOT NULL,
                buzzer_triggered INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        # TABLE 4: Live heartbeat of the physical ESP32 (powers Digital Twin Online/Offline)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS device_state (
                device_id TEXT PRIMARY KEY,
                last_seen TEXT NOT NULL,
                mq135_raw INTEGER,
                oled_status TEXT NOT NULL,
                buzzer_active INTEGER NOT NULL,
                wifi_rssi INTEGER,
                is_simulated INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.commit()


def save_sensor_reading(
    device_id: str,
    mq135_raw: int,
    oled_status: str,
    buzzer_active: bool,
    wifi_rssi: int | None = None,
    is_simulated: bool = False,
) -> str:
    """Save 1 historical row AND update the ESP32's live heartbeat timestamp."""
    now = utc_now_iso()
    buzzer_int = 1 if buzzer_active else 0
    sim_int = 1 if is_simulated else 0

    with get_connection() as conn:
        # Step A: Add a permanent historical record
        conn.execute(
            """
            INSERT INTO sensor_readings
                (device_id, mq135_raw, oled_status, buzzer_active, is_simulated, recorded_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (device_id, mq135_raw, oled_status, buzzer_int, sim_int, now),
        )

        # Step B: Update the single live status row for this ESP32
        conn.execute(
            """
            INSERT INTO device_state
                (device_id, last_seen, mq135_raw, oled_status, buzzer_active, wifi_rssi, is_simulated)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(device_id) DO UPDATE SET
                last_seen = excluded.last_seen,
                mq135_raw = excluded.mq135_raw,
                oled_status = excluded.oled_status,
                buzzer_active = excluded.buzzer_active,
                wifi_rssi = excluded.wifi_rssi,
                is_simulated = excluded.is_simulated
            """,
            (device_id, now, mq135_raw, oled_status, buzzer_int, wifi_rssi, sim_int),
        )
        conn.commit()

    return now


def save_cpcb_reading(
    station_name: str,
    pm25: float | None,
    pm10: float | None,
    aqi: float | None,
    source_timestamp: str | None,
    freshness_status: str,
    is_simulated: bool = False,
) -> str:
    now = utc_now_iso()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO cpcb_readings
                (station_name, pm25, pm10, aqi, source_timestamp, freshness_status, is_simulated, fetched_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                station_name,
                pm25,
                pm10,
                aqi,
                source_timestamp,
                freshness_status,
                1 if is_simulated else 0,
                now,
            ),
        )
        conn.commit()
    return now


def save_alert_if_new(
    severity: str,
    source: str,
    message: str,
    buzzer_triggered: bool,
    cooldown_seconds: int = 60,
) -> bool:
    """Log an alert unless the exact same alert was already saved in the last 60 seconds."""
    now_dt = datetime.now(timezone.utc)
    with get_connection() as conn:
        latest = conn.execute(
            "SELECT severity, message, created_at FROM alerts ORDER BY id DESC LIMIT 1"
        ).fetchone()

        if latest is not None:
            if latest["severity"] == severity and latest["message"] == message:
                prev_dt = datetime.fromisoformat(latest["created_at"])
                if (now_dt - prev_dt).total_seconds() < cooldown_seconds:
                    return False

        conn.execute(
            """
            INSERT INTO alerts (severity, source, message, buzzer_triggered, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (severity, source, message, 1 if buzzer_triggered else 0, now_dt.isoformat()),
        )
        conn.commit()
    return True


def get_latest_sensor_reading() -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM sensor_readings ORDER BY id DESC LIMIT 1").fetchone()
        return dict(row) if row else None


def get_latest_cpcb_reading() -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM cpcb_readings ORDER BY id DESC LIMIT 1").fetchone()
        return dict(row) if row else None


def get_device_state(device_id: str = "breathsafe-esp32-01") -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM device_state WHERE device_id = ?", (device_id,)).fetchone()
        return dict(row) if row else None


def get_sensor_history(limit: int = 100) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM sensor_readings ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in reversed(rows)]


def get_cpcb_history(limit: int = 100) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM cpcb_readings ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in reversed(rows)]


def get_recent_alerts(limit: int = 25) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

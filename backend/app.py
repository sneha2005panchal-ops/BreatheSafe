import sys
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, jsonify, request

sys.path.insert(0, str(Path(__file__).resolve().parent))

import alert_logic
import cpcb_data
import database
database.init_db()

app = Flask(__name__)
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "BreathSafe Backend is Running",
        "status": "success",
        "routes": [
            "/sensor-data",
            "/latest",
            "/history",
            "/device-status",
            "/refresh-cpcb"
        ]
    })

CPCB_REFRESH_SECONDS = 60 if cpcb_data.DATA_MODE == "SIMULATED" else 900
DEFAULT_DEVICE_ID = "breathsafe-esp32-01"


def compute_device_connectivity(device_row: dict | None) -> dict:
    """Check how many seconds ago the ESP32 last sent data -> ONLINE or OFFLINE."""
    if device_row is None:
        return {
            "device_id": DEFAULT_DEVICE_ID,
            "online": False,
            "status": "OFFLINE",
            "seconds_since_last_seen": None,
            "last_seen": None,
            "oled_status": "UNKNOWN",
            "mq135_status": "NO_DATA",
            "buzzer_active": False,
            "wifi_rssi": None,
            "is_simulated": False,
        }

    last_seen_dt = datetime.fromisoformat(device_row["last_seen"])
    age_sec = round((datetime.now(timezone.utc) - last_seen_dt).total_seconds(), 1)
    is_online = age_sec <= alert_logic.DEVICE_OFFLINE_TIMEOUT_SEC

    return {
        "device_id": device_row["device_id"],
        "online": is_online,
        "status": "ONLINE" if is_online else "OFFLINE",
        "seconds_since_last_seen": age_sec,
        "last_seen": device_row["last_seen"],
        "oled_status": device_row["oled_status"] if is_online else "OFFLINE",
        "mq135_status": "ACTIVE" if is_online else "STALE (DEVICE OFFLINE)",
        "buzzer_active": bool(device_row["buzzer_active"]) if is_online else False,
        "wifi_rssi": device_row["wifi_rssi"],
        "is_simulated": bool(device_row["is_simulated"]),
    }


def refresh_cpcb_if_needed(force: bool = False) -> dict | None:
    latest = database.get_latest_cpcb_reading()
    should_fetch = force or (latest is None)

    if not should_fetch and latest is not None:
        elapsed = (
            datetime.now(timezone.utc) - datetime.fromisoformat(latest["fetched_at"])
        ).total_seconds()
        if elapsed >= CPCB_REFRESH_SECONDS:
            should_fetch = True

    if should_fetch:
        data = cpcb_data.fetch_cpcb_data()
        database.save_cpcb_reading(**data)
        latest = database.get_latest_cpcb_reading()

    return latest


@app.route("/sensor-data", methods=["POST"])
def receive_sensor_data():
    """ESP32 sends MQ-135 reading here -> Backend saves to SQL -> Replies with buzzer & CPCB info."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Body must be JSON"}), 400

    try:
        mq135_raw = int(payload.get("mq135_raw"))
    except (TypeError, ValueError):
        return jsonify({"error": "mq135_raw must be an integer"}), 400

    if not (0 <= mq135_raw <= 4095):
        return jsonify({"error": "mq135_raw must be 0 to 4095"}), 400

    device_id = str(payload.get("device_id", DEFAULT_DEVICE_ID))
    oled_status = str(payload.get("oled_status", "OK"))
    wifi_rssi = payload.get("wifi_rssi")
    is_simulated = bool(payload.get("is_simulated", False))

    cpcb_row = refresh_cpcb_if_needed()
    cpcb_aqi = cpcb_row["aqi"] if cpcb_row else None
    cpcb_freshness = cpcb_row["freshness_status"] if cpcb_row else "UNAVAILABLE"

    alert_result = alert_logic.evaluate_alerts(
        mq135_raw=mq135_raw,
        aqi=cpcb_aqi,
        device_online=True,
        cpcb_freshness=cpcb_freshness,
    )

    recorded_at = database.save_sensor_reading(
        device_id=device_id,
        mq135_raw=mq135_raw,
        oled_status=oled_status,
        buzzer_active=alert_result["buzzer_should_activate"],
        wifi_rssi=wifi_rssi,
        is_simulated=is_simulated,
    )

    if alert_result["alert_active"]:
        database.save_alert_if_new(
            severity=alert_result["severity"],
            source=alert_result["source"],
            message=alert_result["summary"],
            buzzer_triggered=alert_result["buzzer_should_activate"],
        )

    return (
        jsonify(
            {
                "status": "ok",
                "recorded_at": recorded_at,
                "buzzer_command": alert_result["buzzer_should_activate"],
                "alert": alert_result,
                "cpcb": {
                    "station_name": cpcb_row["station_name"] if cpcb_row else None,
                    "pm25": cpcb_row["pm25"] if cpcb_row else None,
                    "pm10": cpcb_row["pm10"] if cpcb_row else None,
                    "aqi": cpcb_row["aqi"] if cpcb_row else None,
                    "freshness_status": cpcb_freshness,
                    "is_simulated": bool(cpcb_row["is_simulated"]) if cpcb_row else False,
                },
            }
        ),
        201,
    )


@app.route("/latest", methods=["GET"])
def get_latest():
    """Dashboard calls this every few seconds to refresh the Digital Twin."""
    cpcb_row = refresh_cpcb_if_needed()
    sensor_row = database.get_latest_sensor_reading()
    device_status = compute_device_connectivity(database.get_device_state())

    mq135_val = sensor_row["mq135_raw"] if sensor_row else None
    cpcb_aqi = cpcb_row["aqi"] if cpcb_row else None
    cpcb_freshness = cpcb_row["freshness_status"] if cpcb_row else "UNAVAILABLE"

    alert_result = alert_logic.evaluate_alerts(
        mq135_raw=mq135_val,
        aqi=cpcb_aqi,
        device_online=device_status["online"],
        cpcb_freshness=cpcb_freshness,
    )

    return jsonify(
        {
            "server_time_utc": database.utc_now_iso(),
            "data_mode": cpcb_data.DATA_MODE,
            "device": device_status,
            "local_sensor": {
                "mq135_raw": mq135_val,
                "recorded_at": sensor_row["recorded_at"] if sensor_row else None,
                "is_live": device_status["online"],
                "is_simulated": bool(sensor_row["is_simulated"]) if sensor_row else False,
            },
            "cpcb": {
                "station_name": cpcb_row["station_name"] if cpcb_row else "Unavailable",
                "pm25": cpcb_row["pm25"] if cpcb_row else None,
                "pm10": cpcb_row["pm10"] if cpcb_row else None,
                "aqi": cpcb_row["aqi"] if cpcb_row else None,
                "source_timestamp": cpcb_row["source_timestamp"] if cpcb_row else None,
                "fetched_at": cpcb_row["fetched_at"] if cpcb_row else None,
                "freshness_status": cpcb_freshness,
                "is_simulated": bool(cpcb_row["is_simulated"]) if cpcb_row else False,
            },
            "alert": alert_result,
        }
    )


@app.route("/history", methods=["GET"])
def get_history():
    limit = max(1, min(int(request.args.get("limit", 100)), 500))
    return jsonify(
        {
            "sensor_history": database.get_sensor_history(limit=limit),
            "cpcb_history": database.get_cpcb_history(limit=limit),
            "alerts": database.get_recent_alerts(limit=30),
        }
    )


@app.route("/device-status", methods=["GET"])
def get_device_status():
    device_id = request.args.get("device_id", DEFAULT_DEVICE_ID)
    return jsonify(compute_device_connectivity(database.get_device_state(device_id)))


@app.route("/refresh-cpcb", methods=["POST"])
def force_refresh_cpcb():
    return jsonify({"status": "refreshed", "cpcb": refresh_cpcb_if_needed(force=True)})


if __name__ == "__main__":
    database.init_db()
    print(f"BreathSafe Backend running on port 5000 (CPCB mode: {cpcb_data.DATA_MODE})")
    # host="0.0.0.0" lets your ESP32 on the same Wi-Fi reach your laptop
    app.run(host="0.0.0.0", port=5000, debug=True)
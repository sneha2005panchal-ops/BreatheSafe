
# Local MQ-135 raw 12-bit ADC thresholds (0 to 4095)
# Adjust these after you see your room's clean-air baseline on Serial Monitor

MQ135_WARNING_RAW = 1800
MQ135_CRITICAL_RAW = 2600

# External CPCB station AQI thresholds
# 200+ = Poor, 300+ = Very Poor / Severe

CPCB_AQI_WARNING = 200
CPCB_AQI_CRITICAL = 300

# Mark the physical ESP32 OFFLINE if silent for more than 30 seconds

DEVICE_OFFLINE_TIMEOUT_SEC = 30


def evaluate_alerts(
    mq135_raw: int | None,
    aqi: float | None,
    device_online: bool,
    cpcb_freshness: str,
) -> dict:

    reasons: list[str] = []

    local_level = "NORMAL"
    external_level = "NORMAL"

    # 1. Check local MQ-135 ONLY when physical ESP32 is online

    if device_online and mq135_raw is not None:

        if mq135_raw >= MQ135_CRITICAL_RAW:

            local_level = "CRITICAL"

            reasons.append(
                f"Local MQ-135 high ({mq135_raw} >= {MQ135_CRITICAL_RAW})"
            )

        elif mq135_raw >= MQ135_WARNING_RAW:

            local_level = "WARNING"

            reasons.append(
                f"Local MQ-135 elevated ({mq135_raw} >= {MQ135_WARNING_RAW})"
            )

    # 2. Check external CPCB station AQI ONLY when data is available

    if aqi is not None and cpcb_freshness != "UNAVAILABLE":

        if aqi >= CPCB_AQI_CRITICAL:

            external_level = "CRITICAL"

            reasons.append(
                f"CPCB station AQI critical ({aqi:.0f} >= {CPCB_AQI_CRITICAL})"
            )

        elif aqi >= CPCB_AQI_WARNING:

            external_level = "WARNING"

            reasons.append(
                f"CPCB station AQI poor ({aqi:.0f} >= {CPCB_AQI_WARNING})"
            )

    # 3. Determine overall alert severity

    score = {
        "NORMAL": 0,
        "WARNING": 1,
        "CRITICAL": 2
    }

    overall = {
        0: "NORMAL",
        1: "WARNING",
        2: "CRITICAL"
    }[
        max(
            score[local_level],
            score[external_level]
        )
    ]

    # 4. Identify alert source

    if local_level != "NORMAL" and external_level != "NORMAL":

        source = "COMBINED"

    elif local_level != "NORMAL":

        source = "LOCAL_MQ135"

    elif external_level != "NORMAL":

        source = "EXTERNAL_CPCB"

    else:

        source = "NONE"

    # 5. Buzzer ON for WARNING and CRITICAL

    buzzer_should_activate = overall in (
        "WARNING",
        "CRITICAL"
    )

    # 6. Return alert information

    return {

        "alert_active": overall != "NORMAL",

        "severity": overall,

        "buzzer_should_activate": buzzer_should_activate,

        "source": source,

        "reasons": reasons,

        "summary": (
            "; ".join(reasons)
            if reasons
            else "All readings within normal limits."
        ),
    }

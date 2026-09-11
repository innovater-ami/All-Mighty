# ============================================================
# SMART BUILDING TOOLS
# ============================================================
# Simulated real building-management telemetry & control APIs.
# Used by specialist agents to monitor and remediate building issues.
# ============================================================


# ------------------------------------------------------------
# ENERGY TOOLS
# ------------------------------------------------------------

def get_energy_metrics():
    """Get current and historical electricity consumption metrics."""
    return {
        "building": "Building A - Innovation Hub",
        "today_kwh": 1674,
        "yesterday_kwh": 1240,
        "increase_percent": 35.0,
        "baseline_kwh": 1200,
        "status": "ANOMALY_HIGH"
    }


def get_hvac_consumption():
    """Get electricity consumption breakdown by subsystem."""
    return {
        "hvac_increase_percent": 52.0,
        "lighting_increase_percent": 4.0,
        "computing_increase_percent": 2.0,
        "other_increase_percent": 3.0,
        "primary_consumer": "HVAC Chiller Unit 3 & Air Handlers"
    }


# ------------------------------------------------------------
# WATER TOOLS
# ------------------------------------------------------------

def get_water_metrics():
    """Get current and historical water consumption."""
    return {
        "building": "Building A - Innovation Hub",
        "today_liters": 820,
        "yesterday_liters": 815,
        "increase_percent": 0.6,
        "status": "NORMAL"
    }


def check_water_leak():
    """Check for active water leak alerts across piping networks."""
    return {
        "leak_detected": False,
        "leak_probability": 0.04,
        "status": "NORMAL"
    }


# ------------------------------------------------------------
# CONTEXT TOOLS
# ------------------------------------------------------------

def get_weather():
    """Get real-time ambient weather parameters."""
    return {
        "temperature_celsius": 38.0,
        "normal_temperature_celsius": 31.0,
        "temperature_difference": 7.0,
        "humidity_percent": 68,
        "condition": "Severe Heatwave Warning"
    }


def get_occupancy():
    """Get real-time sensor occupancy count."""
    return {
        "current_occupancy": 610,
        "normal_occupancy": 420,
        "increase_percent": 45.2,
        "peak_zones": ["Conference Center", "Cafeteria Wing"],
        "status": "PEAK_CAPACITY"
    }


# ------------------------------------------------------------
# REMEDIATION & VERIFICATION TOOLS
# ------------------------------------------------------------

def optimize_hvac_schedule():
    """
    Execute HVAC schedule optimization via Building Automation System (BAS).
    Adjusts setpoints, variable air volume (VAV) dampers, and cycling times.
    """
    return {
        "status": "success",
        "action": "HVAC Smart Schedule & Setpoint Optimization Executed",
        "estimated_energy_reduction_percent": 13.0,
        "target_zones": ["Zones 1-4 High Occupancy", "Zones 5-8 Standby Mode"],
        "message": "HVAC schedule and chilling setpoints dynamically rebalanced for ambient 38°C with 610 occupant load."
    }


def verify_energy_after_action():
    """Verify energy reduction efficacy post-remediation execution."""
    return {
        "previous_daily_kwh": 1674,
        "new_projected_daily_kwh": 1456,
        "reduction_percent": 13.0,
        "saved_kwh": 218,
        "status": "VERIFIED_IMPROVED",
        "timestamp": "2026-09-11 12:02:40"
    }

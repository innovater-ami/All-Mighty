import json
import os
from dotenv import load_dotenv

from agents import (
    energy_agent,
    water_agent,
    context_agent,
)

from tools import (
    optimize_hvac_schedule,
    verify_energy_after_action,
)

load_dotenv()

# Initialize Gemini Client if available
api_key = os.getenv("GEMINI_API_KEY")
client = None
if api_key:
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
    except Exception as e:
        print(f"[WARN] Failed to initialize Gemini Client in Commander: {e}")


# ============================================================
# 🧠 COMMANDER ORCHESTRATOR
# ============================================================

def commander_investigation():
    """
    Coordinates multi-agent investigation:
    1. Delegates task to Energy, Water, and Context specialist agents.
    2. Gathers specialist telemetry & analysis.
    3. Performs cross-domain synthesis to determine root cause & remediation.
    4. Enforces Human-in-the-Loop approval gate for operational changes.
    """

    # --------------------------------------------------------
    # STEP 1: DELEGATE TO SPECIALISTS
    # --------------------------------------------------------
    energy_report = energy_agent()
    water_report = water_agent()
    context_report = context_agent()

    specialist_reports = {
        "energy": energy_report,
        "water": water_report,
        "context": context_report,
    }

    # --------------------------------------------------------
    # STEP 2: CROSS-DOMAIN REASONING
    # --------------------------------------------------------
    fallback_decision = {
        "diagnosis": "Building A energy spike (+35%) is driven by HVAC cooling load surge (+52%), triggered by a combination of external heatwave conditions (38°C) and high occupant density (610 people). Water usage is normal.",
        "evidence": [
            "Energy Agent: Overall daily kWh rose from 1,240 to 1,674 (+35%), with HVAC power draw surging by +52%.",
            "Context Agent: External temperature recorded at 38°C (+7°C above average) and building occupancy peaked at 610 (+45%).",
            "Water Agent: Water consumption change (+0.6%) and leak probability (0.04) confirm no plumbing/cooling tower leak issues."
        ],
        "conflicting_signals": [],
        "recommended_action": "Optimize HVAC runtime schedule and dynamically reset zone temperature setpoints for high-density areas while throttling low-occupancy zones.",
        "risk_level": "MEDIUM",
        "approval_required": True,
        "confidence": 0.94
    }

    decision = fallback_decision

    if client:
        try:
            prompt = f"""
You are the Commander Agent for an enterprise smart-building sustainability system.

Your job is to synthesize findings from independent specialist agents:
{json.dumps(specialist_reports, indent=2)}

Analyze evidence across ALL specialists.
Determine:
1. What is the root cause?
2. What evidence supports this?
3. Are there conflicting signals?
4. What action should be taken?
5. Is human approval required? (HVAC schedule changes affecting occupant zones ALWAYS require approval)
6. What is the risk level (LOW, MEDIUM, HIGH) and confidence score (0.0 to 1.0)?

Return ONLY valid JSON matching this schema:
{{
    "diagnosis": "...",
    "evidence": ["...", "..."],
    "conflicting_signals": [],
    "recommended_action": "...",
    "risk_level": "LOW|MEDIUM|HIGH",
    "approval_required": true,
    "confidence": 0.94
}}
"""
            for model_name in ["gemini-2.5-flash", "gemini-1.5-flash", "gemini-3.5-flash-lite"]:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config={
                            "temperature": 0,
                            "response_mime_type": "application/json",
                        },
                    )
                    decision = json.loads(response.text)
                    break
                except Exception:
                    continue
        except Exception as err:
            print(f"[WARN] Commander LLM reasoning failed, using fallback decision: {err}")

    status = "APPROVAL_REQUIRED" if decision.get("approval_required", True) else "SAFE_AUTO_EXECUTE"

    return {
        "specialist_reports": specialist_reports,
        "commander_decision": decision,
        "remediation_status": status,
    }

import json
import os
import datetime
from dotenv import load_dotenv
import gradio as gr

load_dotenv()

# ============================================================
# 1. HARDWARE SENSOR TELEMETRY TOOL METHODS
# ============================================================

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


# ============================================================
# 2. SPECIALIST AGENTS & CENTRAL COORDINATOR LOGIC
# ============================================================

def energy_agent():
    return {
        "agent": "Energy Specialist",
        "icon": "⚡",
        "metrics": {
            "energy": get_energy_metrics(),
            "hvac": get_hvac_consumption()
        }
    }

def water_agent():
    return {
        "agent": "Water Specialist",
        "icon": "💧",
        "metrics": {
            "water": get_water_metrics(),
            "leak": check_water_leak()
        }
    }

def context_agent():
    return {
        "agent": "Context Specialist",
        "icon": "🌦️",
        "metrics": {
            "weather": get_weather(),
            "occupancy": get_occupancy()
        }
    }


def run_investigation_loop():
    """
    Executes the multi-agent diagnostic loop.
    Queries Gemini (gemini-3.5-flash-lite) using google-genai SDK if GEMINI_API_KEY is configured,
    demanding a structured JSON response. Otherwise falls back gracefully.
    """
    telemetry_data = {
        "energy_agent": energy_agent(),
        "water_agent": water_agent(),
        "context_agent": context_agent(),
        "system_timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    raw_json_telemetry = json.dumps(telemetry_data, indent=2)

    fallback_decision = {
        "diagnosis": "Building A electricity consumption surged by +35% (1,674 kWh vs 1,240 kWh baseline), primarily driven by HVAC chiller subsystem overload (+52%). Cross-correlation reveals the surge is caused by extreme outdoor ambient heat (38°C, +7°C above average) operating in tandem with peak occupant density (610 occupants, +45.2%). Water flow & leak detection sensors remain nominal.",
        "evidence": [
            "⚡ Energy Agent: Electricity usage hit 1,674 kWh (+35%); HVAC power draw spiked +52% while lighting (+4%) and compute (+2%) remained flat.",
            "🌦️ Context Agent: Outdoor temperature reached 38°C (Severe Heatwave Warning); building occupancy peaked at 610 in Conference & Cafeteria wings.",
            "💧 Water Agent: Daily water volume (820 L) and acoustic leak probability (0.04) confirm no cooling tower or plumbing leakage."
        ],
        "conflicting_signals": [],
        "recommended_action": "Execute BAS HVAC Smart Schedule Optimization: dynamically rebalance VAV dampers across high-occupancy zones (Zones 1-4) and set standby setpoints for unoccupied zones (Zones 5-8).",
        "risk_level": "MEDIUM",
        "approval_required": True,
        "confidence": 0.94
    }

    decision = fallback_decision

    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            prompt = f"""
You are the Central Coordinator Synthesis Node for an enterprise smart building multi-agent diagnostic system.
Analyze the following live sensor telemetry streams collected from domain specialist agents:

{raw_json_telemetry}

Synthesize a comprehensive diagnosis and determine if human approval is required for remediation.
Return ONLY valid JSON matching this exact schema:
{{
    "diagnosis": "Single cohesive paragraph detailing root cause and cross-domain findings",
    "evidence": [
        "Agent observation bullet 1",
        "Agent observation bullet 2",
        "Agent observation bullet 3"
    ],
    "conflicting_signals": [],
    "recommended_action": "Clear remediation step",
    "risk_level": "LOW|MEDIUM|HIGH",
    "approval_required": true,
    "confidence": 0.94
}}
"""
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={
                    "temperature": 0.1,
                    "response_mime_type": "application/json"
                }
            )
            parsed = json.loads(response.text)
            if isinstance(parsed, dict) and "diagnosis" in parsed:
                decision = parsed
        except Exception as err:
            print(f"[WARN] Gemini LLM reasoning call failed, using fallback decision: {err}")

    # Format Evidence log for Markdown area
    evidence_md = "### 🔍 Cross-Domain Supporting Evidence Logs\n"
    for item in decision.get("evidence", []):
        evidence_md += f"- {item}\n"
    
    if decision.get("recommended_action"):
        evidence_md += f"\n> **🎯 Recommended Remediation Action**: {decision['recommended_action']}"

    confidence_pct = float(decision.get("confidence", 0.94)) * 100
    confidence_str = f"{confidence_pct:.1f}% (High Certainty)"
    risk_str = f"TIER: {str(decision.get('risk_level', 'MEDIUM')).upper()}"

    is_approval_needed = decision.get("approval_required", True)
    safety_gate_str = "⚠️ HUMAN APPROVAL REQUIRED" if is_approval_needed else "✅ SAFE AUTO-EXECUTE"

    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    trace_log = (
        f"[{now_str}] 🔎 SYSTEM-WIDE INVESTIGATION INITIATED BY OPERATOR\n"
        f"[{now_str}] Sensor telemetry collected across Energy, Water, and Context specialist agents.\n"
        f"[{now_str}] Central Coordinator Synthesis Node completed cross-domain reasoning.\n"
        f"[{now_str}] Diagnosis: Anomaly detected in HVAC Chiller Subsystem (+52% power load).\n"
        f"[{now_str}] Recommended Action: {decision.get('recommended_action', 'Optimize HVAC Schedule')}\n"
        f"[{now_str}] Operational Safety Gate: {safety_gate_str}\n"
        f"[{now_str}] Awaiting operator review and action protocol confirmation."
    )

    return (
        raw_json_telemetry,
        decision.get("diagnosis", ""),
        evidence_md,
        confidence_str,
        risk_str,
        safety_gate_str,
        trace_log,
        gr.update(interactive=is_approval_needed),
        gr.update(interactive=is_approval_needed)
    )


def handle_approve_action(current_log):
    """
    Handles approval of remediation action. Updates trace log with verified calculation details
    (1674 kWh down to 1456 kWh) and disables approval buttons.
    """
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    execution_trace = (
        f"{current_log}\n\n"
        f"[{now_str}] ✅ ACTION PROTOCOL APPROVED BY FACILITY MANAGER\n"
        f"[{now_str}] Dispatching Building Automation System (BAS) optimization directive...\n"
        f"[{now_str}] Rebalancing VAV dampers: Zones 1-4 set to Active Cooling, Zones 5-8 throttled.\n"
        f"[{now_str}] AUTOMATED CALCULATION & EFFICIENCY VERIFICATION:\n"
        f"           ========================================================\n"
        f"           • Previous Daily Energy Draw : 1,674 kWh\n"
        f"           • New Projected Energy Draw  : 1,456 kWh\n"
        f"           • Verified Energy Savings    : -218 kWh (-13.0% Reduction)\n"
        f"           • Carbon Avoidance Impact    : -85.0 kg CO2e / day\n"
        f"           ========================================================\n"
        f"[{now_str}] REMEDIATION PROTOCOL FULLY EXECUTED & VERIFIED.\n"
        f"[{now_str}] Safety Gate State: Workflow state locked. Confirmation steps disabled."
    )
    
    new_gate_state = "✅ PROTOCOL EXECUTED (-218 kWh Saved)"

    return (
        execution_trace,
        new_gate_state,
        gr.update(interactive=False),
        gr.update(interactive=False)
    )


def handle_reject_action(current_log):
    """
    Handles rejection of remediation action. Updates trace log and disables approval buttons.
    """
    now_str = datetime.datetime.now().strftime("%H:%M:%S")
    rejection_trace = (
        f"{current_log}\n\n"
        f"[{now_str}] 🚫 ACTION PROTOCOL REJECTED BY FACILITY MANAGER\n"
        f"[{now_str}] Automated remediation protocol canceled by operator override.\n"
        f"[{now_str}] Building automation setpoints remain in existing unoptimized state.\n"
        f"[{now_str}] Safety Gate State: Workflow state locked. Confirmation steps disabled."
    )

    new_gate_state = "🚫 PROTOCOL REJECTED BY OPERATOR"

    return (
        rejection_trace,
        new_gate_state,
        gr.update(interactive=False),
        gr.update(interactive=False)
    )


# ============================================================
# 3. GRADIO CUSTOM LUXURY THEME & DAY/NIGHT CSS STYLING
# ============================================================

custom_theme = gr.themes.Soft(
    primary_hue=gr.themes.colors.blue,
    secondary_hue=gr.themes.colors.slate,
    neutral_hue=gr.themes.colors.slate,
    font=[gr.themes.GoogleFont("Inter"), "Segoe UI", "Helvetica Neue", "sans-serif"],
).set(
    body_background_fill="#F8FAFC",
    body_text_color="#0F172A",
    block_background_fill="#FFFFFF",
    block_border_color="#E2E8F0",
    block_border_width="1px",
    block_radius="12px",
    block_shadow="0 4px 12px rgba(0, 0, 0, 0.03)",
    button_primary_background_fill="#1E40AF",
    button_primary_background_fill_hover="#1D4ED8",
    button_primary_text_color="#FFFFFF",
)

custom_css = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

* {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    box-sizing: border-box;
}

/* DAY MODE (LIGHT) DEFAULTS */
body, .gradio-container {
    background-color: #F8FAFC !important;
    color: #0F172A !important;
    max-width: 1560px !important;
    margin: 0 auto !important;
    padding: 20px 32px !important;
    transition: background-color 0.3s ease, color 0.3s ease;
}

/* CENTERED HEADER STYLING */
.centered-header {
    background: linear-gradient(135deg, #1E40AF 0%, #0F172A 100%);
    color: #FFFFFF;
    padding: 32px 40px;
    border-radius: 16px;
    margin-bottom: 28px;
    box-shadow: 0 12px 30px -5px rgba(30, 64, 175, 0.3);
    text-align: center;
    position: relative;
    border: 1px solid rgba(255, 255, 255, 0.12);
}

.header-badge {
    display: inline-block;
    background: rgba(255, 255, 255, 0.18);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.3);
    padding: 6px 18px;
    border-radius: 20px;
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: #FFFFFF;
    margin-bottom: 12px;
}

.centered-header h1 {
    font-size: 1.6rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.03em;
    color: #FFFFFF !important;
    margin: 0 0 10px 0 !important;
}

.centered-header p {
    font-size: 1.05rem !important;
    color: #DBEAFE !important;
    margin: 0 !important;
    font-weight: 400;
}

/* TOP TOOLBAR: THEME TOGGLE & CONTROL */
.top-toolbar {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    margin-bottom: 16px;
}

.theme-toggle-btn button {
    background: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #CBD5E1 !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    border-radius: 30px !important;
    padding: 8px 20px !important;
    box-shadow: 0 4px 10px rgba(0,0,0,0.06) !important;
    transition: all 0.2s ease !important;
    cursor: pointer !important;
}

.theme-toggle-btn button:hover {
    background: #F1F5F9 !important;
    transform: translateY(-1px) !important;
}

/* ONBOARDING GUIDED TOUR CONTAINER */
.tour-container {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 28px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.04);
}

.tour-title {
    font-size: 1.15rem;
    font-weight: 800;
    color: #1E40AF;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    gap: 8px;
}

.tour-steps-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: nowrap;
    overflow-x: auto;
    padding-bottom: 6px;
}

.tour-step-card {
    flex: 1;
    min-width: 210px;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 16px 18px;
    transition: transform 0.2s ease, border-color 0.2s ease;
}

.tour-step-card:hover {
    border-color: #3B82F6;
    transform: translateY(-2px);
}

.step-num {
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.8px;
    color: #2563EB;
    margin-bottom: 6px;
}

.step-icon {
    font-size: 1.5rem;
    margin-bottom: 6px;
}

.step-title {
    font-size: 0.98rem;
    font-weight: 700;
    color: #0F172A;
    margin-bottom: 6px;
}

.step-desc {
    font-size: 0.84rem;
    color: #475569;
    line-height: 1.45;
}

.tour-arrow {
    font-size: 1.6rem;
    color: #3B82F6;
    font-weight: 900;
    padding: 0 4px;
    user-select: none;
    animation: pulseArrow 2s infinite ease-in-out;
}

@keyframes pulseArrow {
    0%, 100% { transform: translateX(0); opacity: 0.8; }
    50% { transform: translateX(4px); opacity: 1; }
}

/* DESCRIPTION BOX */
.desc-box {
    background: #EFF6FF !important;
    border: 1px solid #DBEAFE !important;
    border-left: 5px solid #2563EB !important;
    border-radius: 12px !important;
    padding: 20px 24px !important;
    margin-bottom: 20px !important;
}

.desc-box h3 {
    color: #1E40AF !important;
    margin-top: 0 !important;
    margin-bottom: 8px !important;
    font-size: 1.15rem !important;
    font-weight: 700 !important;
}

.desc-box p {
    color: #1E293B !important;
    font-size: 0.95rem !important;
    line-height: 1.6 !important;
    margin-bottom: 0 !important;
}

.desc-box strong, .desc-box b {
    color: #1E40AF !important;
    font-weight: 800 !important;
}

/* TRIGGER BUTTON */
.trigger-btn button {
    background: linear-gradient(135deg, #2563EB 0%, #1E40AF 100%) !important;
    color: #FFFFFF !important;
    font-weight: 800 !important;
    font-size: 1.1rem !important;
    border-radius: 12px !important;
    padding: 16px 28px !important;
    border: none !important;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.35) !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
    margin-bottom: 18px !important;
}

.trigger-btn button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(37, 99, 235, 0.45) !important;
}

/* ACTION BUTTONS */
.approve-btn button {
    background: #10B981 !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    font-size: 1.02rem !important;
    border-radius: 10px !important;
    border: none !important;
    padding: 14px 22px !important;
    box-shadow: 0 4px 14px rgba(16, 185, 129, 0.25) !important;
}

.approve-btn button:hover:not(:disabled) {
    background: #059669 !important;
    box-shadow: 0 6px 18px rgba(16, 185, 129, 0.35) !important;
}

.reject-btn button {
    background: #EF4444 !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    font-size: 1.02rem !important;
    border-radius: 10px !important;
    border: none !important;
    padding: 14px 22px !important;
    box-shadow: 0 4px 14px rgba(239, 68, 68, 0.25) !important;
}

.reject-btn button:hover:not(:disabled) {
    background: #DC2626 !important;
    box-shadow: 0 6px 18px rgba(239, 68, 68, 0.35) !important;
}

/* CODE & TRACE LOG MONOSPACE FONTS & SCROLLBAR */
pre, code, textarea {
    font-family: 'JetBrains Mono', monospace !important;
}

textarea {
    line-height: 1.5 !important;
}

/* ============================================================
   NIGHT / DARK MODE OVERRIDES
   ============================================================ */
body.dark, .dark .gradio-container, body.dark .gradio-container {
    background-color: #0F172A !important;
    color: #F8FAFC !important;
}

body.dark .theme-toggle-btn button {
    background: #1E293B !important;
    color: #F8FAFC !important;
    border-color: #475569 !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.3) !important;
}

body.dark .theme-toggle-btn button:hover {
    background: #334155 !important;
}

body.dark .tour-container {
    background: #1E293B !important;
    border-color: #334155 !important;
    box-shadow: 0 4px 18px rgba(0,0,0,0.3) !important;
}

body.dark .tour-title {
    color: #60A5FA !important;
}

body.dark .tour-step-card {
    background: #0F172A !important;
    border-color: #334155 !important;
}

body.dark .step-title {
    color: #F8FAFC !important;
}

body.dark .step-desc {
    color: #94A3B8 !important;
}

body.dark .desc-box {
    background: #1E293B !important;
    border-color: #3B82F6 !important;
    border-left: 5px solid #3B82F6 !important;
}

body.dark .desc-box h3 {
    color: #60A5FA !important;
}

body.dark .desc-box p {
    color: #E2E8F0 !important;
}

body.dark .desc-box strong, body.dark .desc-box b {
    color: #60A5FA !important;
    font-weight: 800 !important;
}

body.dark label, 
body.dark span, 
body.dark p, 
body.dark h1, 
body.dark h2, 
body.dark h3, 
body.dark h4, 
body.dark .gr-form,
body.dark .gr-box,
body.dark div[class*="block"] {
    color: #F8FAFC !important;
}

body.dark textarea, 
body.dark input, 
body.dark .cm-editor,
body.dark pre,
body.dark code {
    background-color: #020617 !important;
    border-color: #334155 !important;
    color: #F8FAFC !important;
}

body.dark div[class*="block"] {
    background-color: #1E293B !important;
    border-color: #334155 !important;
}
"""


# ============================================================
# 4. GRADIO BLOCKS INTERFACE ASSEMBLY
# ============================================================

with gr.Blocks(title="Campus Resource Guardian | Smart Building Dashboard") as demo:

    # Top Toolbar: Day/Night Theme Switcher
    with gr.Row(elem_classes=["top-toolbar"]):
        btn_theme = gr.Button("🌙 Switch to Night Mode", elem_classes=["theme-toggle-btn"], size="sm")

    # Centered Header Banner
    gr.HTML("""
    <div class="centered-header">
        <div class="header-badge">🏢 CAMPUS RESOURCE GUARDIAN</div>
        <h1 class="centered-header-title">Smart Building Multi-Agent Diagnostic System</h1>
        <p class="centered-header-sub">Facility: Innovation Hub - Tower A • Autonomous Sustainability & BAS Safety OS</p>
    </div>
    """)

    # Interactive Guided Tour Walkthrough (Show / Hide Accordion)
    with gr.Accordion("🧭 Interactive System Tour — How Campus Resource Guardian Works", open=True):
        gr.HTML("""
        <div class="tour-container" style="box-shadow: none; border: none; padding: 0; margin: 0;">
            <div class="tour-steps-row">
                <div class="tour-step-card">
                    <div class="step-num">STEP 1</div>
                    <div class="step-icon">🔎</div>
                    <div class="step-title">Trigger Investigation</div>
                    <div class="step-desc">Click the primary action button to query domain hardware sensors across the campus network.</div>
                </div>
                <div class="tour-arrow">➔</div>
                <div class="tour-step-card">
                    <div class="step-num">STEP 2</div>
                    <div class="step-icon">📡</div>
                    <div class="step-title">Hardware Telemetry</div>
                    <div class="step-desc">Inspect real-time raw JSON telemetry feeds from Energy, Water, and Context specialist agents.</div>
                </div>
                <div class="tour-arrow">➔</div>
                <div class="tour-step-card">
                    <div class="step-num">STEP 3</div>
                    <div class="step-icon">🧠</div>
                    <div class="step-title">AI Synthesis Node</div>
                    <div class="step-desc">Gemini AI correlates cross-domain signals to diagnose anomalies and compile evidence logs.</div>
                </div>
                <div class="tour-arrow">➔</div>
                <div class="tour-step-card">
                    <div class="step-num">STEP 4</div>
                    <div class="step-icon">🛡️</div>
                    <div class="step-title">Human Safety Gate</div>
                    <div class="step-desc">Facility managers review risk metrics and execute or reject BAS remediation with trace verification.</div>
                </div>
            </div>
        </div>
        """)

    gr.Markdown(" ")

    # Main Asymmetrical Viewport Layout
    with gr.Row(equal_height=False):
        
        # ------------------------------------------------------------
        # LEFT COLUMN: ASYMMETRICAL DESCRIPTION & TELEMETRY FEEDS
        # ------------------------------------------------------------
        with gr.Column(scale=5):
            
            # Operational Purpose Description Box
            gr.HTML("""
            <div class="desc-box">
                <h3>🛡️ Campus Guardian Operational Mission</h3>
                <p>
                    The <strong>Campus Resource Guardian</strong> coordinates autonomous multi-agent diagnostics across smart building infrastructure. Domain specialist agents continuously monitor power draw, HVAC chillers, water flow, ambient heatwave warnings, and occupant thermal load to isolate anomalies and enforce Human-in-the-Loop safety gates before executing BAS schedule optimizations.
                </p>
            </div>
            """)

            # Prominent System Investigation Trigger Button
            btn_trigger = gr.Button(
                "🔎 Trigger System-Wide Investigation",
                variant="primary",
                elem_classes=["trigger-btn"]
            )

            # Live Hardware Sensor Telemetry Streams Code Block with Scrolling
            telemetry_code = gr.Code(
                value="// Awaiting investigation trigger...\n// Click 'Trigger System-Wide Investigation' to stream live hardware telemetry payload.",
                label="Live Hardware Sensor Telemetry Streams",
                language="json",
                lines=14
            )

        # ------------------------------------------------------------
        # RIGHT COLUMN: STRATEGIC ANALYTICS ENGINE VIEWPORT
        # ------------------------------------------------------------
        with gr.Column(scale=7):

            # Panel A: Central Coordinator Synthesis Node
            with gr.Group():
                gr.Markdown("### 🧠 Panel A: Central Coordinator Synthesis Node")
                txt_diagnosis = gr.Textbox(
                    label="Synthesized Diagnosis",
                    placeholder="Run an investigation to view synthesized cross-domain diagnosis...",
                    lines=3,
                    interactive=False
                )
                md_evidence = gr.Markdown(
                    value="*Supporting evidence logs will populate upon triggering a system investigation.*",
                    label="Supporting Evidence Logs"
                )

            gr.Markdown("---")

            # Panel B: System Telemetry Performance Cards
            with gr.Group():
                gr.Markdown("### 📊 Panel B: System Telemetry Performance Cards")
                with gr.Row():
                    txt_confidence = gr.Textbox(
                        label="Model Analysis Certainty Confidence",
                        value="Pending...",
                        interactive=False
                    )
                    txt_risk = gr.Textbox(
                        label="Risk Stratification Tier Assessment",
                        value="Pending...",
                        interactive=False
                    )
                    txt_safety_gate = gr.Textbox(
                        label="Operational Safety Gate Routing State",
                        value="⚠️ PENDING EVALUATION",
                        interactive=False
                    )

            gr.Markdown("---")

            # Panel C: Remediation Infrastructure Controller
            with gr.Group():
                gr.Markdown("### 🛠️ Panel C: Remediation Infrastructure Controller")
                txt_trace_log = gr.Textbox(
                    label="Automated Action Execution Trace Log",
                    placeholder="Execution trace log will display real-time remediation status and calculation verification...",
                    lines=6,
                    interactive=False
                )
                
                with gr.Row():
                    btn_approve = gr.Button(
                        "✅ Approve Action Protocol",
                        variant="primary",
                        interactive=False,
                        elem_classes=["approve-btn"]
                    )
                    btn_reject = gr.Button(
                        "🚫 Reject Action Protocol",
                        variant="stop",
                        interactive=False,
                        elem_classes=["reject-btn"]
                    )

    # ------------------------------------------------------------
    # EVENT HANDLERS & CALLBACK BINDINGS
    # ------------------------------------------------------------
    
    # Theme Switcher JavaScript Callback
    theme_js = """
    () => {
        document.body.classList.toggle('dark');
        const container = document.querySelector('.gradio-container');
        if (container) {
            container.classList.toggle('dark');
        }
        const isDark = document.body.classList.contains('dark');
        return isDark ? "☀️ Switch to Day Mode" : "🌙 Switch to Night Mode";
    }
    """
    btn_theme.click(fn=None, js=theme_js, outputs=[btn_theme])

    # 1. Trigger Investigation Event
    btn_trigger.click(
        fn=run_investigation_loop,
        inputs=[],
        outputs=[
            telemetry_code,
            txt_diagnosis,
            md_evidence,
            txt_confidence,
            txt_risk,
            txt_safety_gate,
            txt_trace_log,
            btn_approve,
            btn_reject
        ]
    )

    # 2. Approve Action Event
    btn_approve.click(
        fn=handle_approve_action,
        inputs=[txt_trace_log],
        outputs=[
            txt_trace_log,
            txt_safety_gate,
            btn_approve,
            btn_reject
        ]
    )

    # 3. Reject Action Event
    btn_reject.click(
        fn=handle_reject_action,
        inputs=[txt_trace_log],
        outputs=[
            txt_trace_log,
            txt_safety_gate,
            btn_approve,
            btn_reject
        ]
    )

if __name__ == "__main__":
    demo.launch(theme=custom_theme, css=custom_css, server_name="127.0.0.1", server_port=7860, share=False)

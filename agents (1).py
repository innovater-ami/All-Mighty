import json
import os

from dotenv import load_dotenv
from google import genai

from tools import (
    get_energy_metrics,
    get_hvac_consumption,
    get_water_metrics,
    check_water_leak,
    get_weather,
    get_occupancy,
)

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# ============================================================
# HELPER: ASK THE LLM TO ANALYZE A SPECIALIST'S DATA
# ============================================================

def analyze_with_llm(agent_name, mission, data):

    prompt = f"""
You are the {agent_name} in a multi-agent
smart building sustainability system.

Your mission:
{mission}

You have access to the following tool results:

{json.dumps(data, indent=2)}

Analyze ONLY the information provided.

Identify:
1. Important observations
2. Any anomaly
3. Possible cause
4. Confidence from 0 to 1
5. Whether another agent's information would be useful

Return ONLY valid JSON:

{{
    "observations": ["..."],
    "anomaly": "...",
    "possible_cause": "...",
    "confidence": 0.0,
    "needs_cross_domain_context": true
}}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "temperature": 0,
            "response_mime_type": "application/json",
        },
    )

    return json.loads(response.text)


# ============================================================
# ⚡ ENERGY SPECIALIST
# ============================================================

def energy_agent():

    print("⚡ ENERGY AGENT")
    print("   → Checking energy consumption...")

    energy = get_energy_metrics()

    print("   → Checking HVAC consumption...")

    hvac = get_hvac_consumption()

    data = {
        "energy_metrics": energy,
        "hvac_consumption": hvac,
    }

    result = analyze_with_llm(
        agent_name="Energy Specialist",
        mission="""
Investigate abnormal electricity consumption.

Determine:
- whether energy consumption is anomalous
- which subsystem contributes most
- whether HVAC appears responsible
""",
        data=data,
    )

    return {
        "agent": "Energy Specialist",
        "tool_data": data,
        "analysis": result,
    }


# ============================================================
# 💧 WATER SPECIALIST
# ============================================================

def water_agent():

    print("💧 WATER AGENT")
    print("   → Checking water consumption...")

    water = get_water_metrics()

    print("   → Checking for leaks...")

    leak = check_water_leak()

    data = {
        "water_metrics": water,
        "leak_detection": leak,
    }

    result = analyze_with_llm(
        agent_name="Water Specialist",
        mission="""
Investigate abnormal water consumption.

Determine:
- whether water usage is anomalous
- whether a leak is likely
- whether the water system provides evidence
  for a broader building problem
""",
        data=data,
    )

    return {
        "agent": "Water Specialist",
        "tool_data": data,
        "analysis": result,
    }


# ============================================================
# 🌦️ CONTEXT SPECIALIST
# ============================================================

def context_agent():

    print("🌦️ CONTEXT AGENT")
    print("   → Checking weather...")

    weather = get_weather()

    print("   → Checking occupancy...")

    occupancy = get_occupancy()

    data = {
        "weather": weather,
        "occupancy": occupancy,
    }

    result = analyze_with_llm(
        agent_name="Context Specialist",
        mission="""
Investigate environmental and operational conditions.

Determine:
- whether weather is unusual
- whether occupancy is unusual
- whether these conditions could explain
  increased building energy demand
""",
        data=data,
    )

    return {
        "agent": "Context Specialist",
        "tool_data": data,
        "analysis": result,
    }


# ============================================================
# TEST THE THREE SPECIALISTS
# ============================================================

if __name__ == "__main__":

    print("\n" + "=" * 60)
    print("SMART BUILDING SPECIALIST AGENTS")
    print("=" * 60)

    print("\nStarting Energy Agent...\n")
    energy_result = energy_agent()

    print("\nStarting Water Agent...\n")
    water_result = water_agent()

    print("\nStarting Context Agent...\n")
    context_result = context_agent()

    print("\n" + "=" * 60)
    print("SPECIALIST REPORTS")
    print("=" * 60)

    print("\n⚡ ENERGY")
    print(json.dumps(energy_result, indent=2))

    print("\n💧 WATER")
    print(json.dumps(water_result, indent=2))

    print("\n🌦️ CONTEXT")
    print(json.dumps(context_result, indent=2))
# weather-agent with TAO – AI-driven tool selection + interactive loop + full tracing

import json
import requests
import textwrap
import time
from langchain_ollama import ChatOllama

# ── 1. Open-Meteo weather-code lookup ──────────────────────────────────────
WEATHER_CODES = {
    0:  "Clear sky",                     1:  "Mainly clear",
    2:  "Partly cloudy",                 3:  "Overcast",
    45: "Fog",                           48: "Depositing rime fog",
    51: "Light drizzle",                 53: "Moderate drizzle",
    55: "Dense drizzle",                 56: "Light freezing drizzle",
    57: "Dense freezing drizzle",        61: "Slight rain",
    63: "Moderate rain",                 65: "Heavy rain",
    66: "Light freezing rain",           67: "Heavy freezing rain",
    71: "Slight snow fall",              73: "Moderate snow fall",
    75: "Heavy snow fall",               77: "Snow grains",
    80: "Slight rain showers",           81: "Moderate rain showers",
    82: "Violent rain showers",          85: "Slight snow showers",
    86: "Heavy snow showers",            95: "Thunderstorm",
    96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail",
}

# ── 2. Tools ───────────────────────────────────────────────────────────────
def geocode_location(name: str) -> dict:
    """
    Look up coordinates for a place name via Open-Meteo's geocoding API.
        On success: {"name": str, "lat": float, "lon": float, "country": str}
        On failure: {"error": "Location '<name>' not found"}
    """
    url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={name}&count=1&language=en&format=json"
    )
    # Retry up to 3 times, like get_weather
    max_retries = 3
    for attempt in range(max_retries):
        try:
            r = requests.get(url, timeout=15)
            r.raise_for_status()
            results = r.json().get("results")
            break
        except (requests.Timeout, requests.ConnectionError):
            if attempt == max_retries - 1:
                raise  # Re-raise on final attempt
            print(f"  ⚠️  Retry {attempt + 1}/{max_retries - 1} after timeout...")
            time.sleep(2)  # Wait 2 seconds before retrying
    if not results:
        return {"error": f"Location '{name}' not found"}
    top = results[0]
    return {
        "name":    top["name"],
        "lat":     top["latitude"],
        "lon":     top["longitude"],
        "country": top.get("country", ""),
    }

def get_weather(lat: float, lon: float) -> dict:
    """
    Return today's forecast:
        { "high": °C, "low": °C, "conditions": str }
    """
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&daily=weathercode,temperature_2m_max,temperature_2m_min"
        "&forecast_days=1&timezone=auto"
    )

    # Retry up to 3 times
    max_retries = 3
    for attempt in range(max_retries):
        try:
            r = requests.get(url, timeout=15)
            r.raise_for_status()
            daily = r.json()["daily"]
            return {
                "high":       daily["temperature_2m_max"][0],
                "low":        daily["temperature_2m_min"][0],
                "conditions": WEATHER_CODES.get(daily["weathercode"][0], "Unknown"),
            }
        except (requests.Timeout, requests.ConnectionError) as e:
            if attempt == max_retries - 1:
                raise  # Re-raise on final attempt
            print(f"  ⚠️  Retry {attempt + 1}/{max_retries - 1} after timeout...")
            time.sleep(2)  # Wait 2 seconds before retrying

# ── 3. Tool registry ────────────────────────────────────────────────────────
TOOLS = {
    "geocode_location": geocode_location,
    "get_weather":      get_weather,
}

# ── 4. LLM client ───────────────────────────────────────────────────────────
llm = ChatOllama(model="llama3.2", temperature=0.0)

# ── 5. System prompt ────────────────────────────────────────────────────────
SYSTEM = textwrap.dedent("""
You are a weather agent with two tools:

geocode_location(name:str)
    → {"name": str, "lat": float, "lon": float, "country": str}
      or {"error": str} when the location does not exist
    Use this FIRST to convert a place name into coordinates.
    Do NOT guess coordinates yourself.

get_weather(lat:float, lon:float)
    → {"high": float, "low": float, "conditions": str}
    Returns today's weather forecast with temperatures in Celsius.
    Only call this AFTER geocode_location returns valid coordinates.

You MUST follow this exact format. Do NOT add extra text or explanations.

To use a tool, output EXACTLY this format:
Thought: <your reasoning>
Action: <tool_name>
Args: <json object of arguments>

Example (step 1 — geocode):
Thought: I need coordinates for London before I can get the weather.
Action: geocode_location
Args: {"name": "London"}

Example (step 2 — weather, after receiving the geocode observation):
Thought: I have London's coordinates, now I can fetch the weather.
Action: get_weather
Args: {"lat": 51.5074, "lon": -0.1278}

When you have the information needed to answer, output:
Thought: <your reasoning>
Final: <complete natural language answer - NO Thought/Action/Args format here>

Example of Final (success):
Thought: I now have the weather data for London.
Final: Today in London will be Slight rain showers with a high of 12.7°C and a low of 8.6°C.

Example of Final (location not found):
Thought: geocode_location returned an error, so this is not a real place.
Final: I can't get weather for 'Atlantis' — it does not appear to be a real location.

CRITICAL RULES:
1. Follow the format EXACTLY - every response must start with "Thought:"
2. NEVER make up or hallucinate tool results or coordinates
3. After outputting Action/Args, STOP and wait for Observation
4. Only proceed after you receive the actual Observation
5. If geocode_location returns an "error" field, do NOT call get_weather —
   go straight to a Final that tells the user the location was not found
6. After "Final:" output ONLY plain text - do NOT use Thought/Action/Args format
""").strip()

# ── 6. TAO run helper ───────────────────────────────────────────────────────
def run(question: str) -> str:
    """Execute the TAO loop, letting the AI decide which tools to call."""
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user",   "content": question},
    ]

    print("\n--- Thought → Action → Observation loop ---\n")

    max_iterations = 5  # Safety limit
    tool_calls = 0      # how many tools actually ran
    for i in range(max_iterations):
        # Get AI's next step
        reply = llm.invoke(messages)
        response = reply.content.strip()

        # Keep only the first tool call - anything after its Args line
        # (a made-up Observation or Final) is the model guessing.
        if "Action:" in response and "Args:" in response:
            args_end = response.find("\n", response.find("Args:"))
            if args_end != -1:
                response = response[:args_end]
        print(response + "\n")

        # A Final before any tool ran is a guess - send it back
        if "Final:" in response and tool_calls == 0:
            print("⚠️  Final answer before any tool call - asking for geocode_location first\n")
            messages.append({"role": "assistant", "content": response})
            messages.append({"role": "user", "content": "Observation: no tool has been called yet. Call geocode_location first."})
            continue

        # Check if AI is done
        if "Final:" in response:
            # Extract and return the final answer
            final = response.split("Final:")[1].strip()
            return final

        # Parse and execute the tool call
        if "Action:" in response and "Args:" in response:
            try:
                # Extract action and args
                action_line = response.split("Action:")[1].split("\n")[0].strip()
                args_text = response.split("Args:")[1].split("\n")[0].strip()

                # Get the tool function
                tool_name = action_line
                tool_func = TOOLS.get(tool_name)

                if tool_func is None:
                    print(f"⚠️  Unknown tool: '{tool_name}'\n")
                    print(f"Available tools: {list(TOOLS.keys())}\n")
                    break

                # Parse arguments and call the tool
                args = json.loads(args_text)
                observation = tool_func(**args)
                tool_calls += 1
                print(f"Observation: {observation}\n")

                # Add to conversation history
                messages.append({"role": "assistant", "content": response})
                messages.append({"role": "user", "content": f"Observation: {observation}"})
            except json.JSONDecodeError as e:
                print(f"⚠️  Failed to parse Args as JSON: {e}\n")
                print(f"Args text was: {args_text}\n")
                break
            except Exception as e:
                print(f"⚠️  Error executing tool: {e}\n")
                break
        else:
            print("⚠️  AI response missing Action/Args format\n")
            print(f"Expected format:\nThought: ...\nAction: <tool_name>\nArgs: <json>\n")
            print(f"Got:\n{response[:200]}...\n")
            break

    return "Sorry, I couldn't complete the task."

# ── 7. Interactive loop ────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Weather-forecast agent (type 'exit' to quit)\n")
    while True:
        loc = input("Location (or 'exit'): ").strip()
        if loc.lower() == "exit":
            print("Goodbye!")
            break

        # Build the question for the agent
        query = f"What is the predicted weather today for {loc}?"

        try:
            answer = run(query)
            print(f"\n✓ {answer}\n")
        except Exception as e:
            print(f"⚠️  Error: {e}\n")

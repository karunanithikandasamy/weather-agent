import os
import requests
import anthropic
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def get_weather(city: str) -> dict:
    """Fetch current weather data for a given city from OpenWeatherMap."""
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": WEATHER_API_KEY,
        "units": "metric",
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def format_weather(data: dict) -> str:
    """Format raw weather data into a readable string for Claude."""
    city = data["name"]
    country = data["sys"]["country"]
    temp = data["main"]["temp"]
    feels_like = data["main"]["feels_like"]
    humidity = data["main"]["humidity"]
    description = data["weather"][0]["description"]
    wind_speed = data["wind"]["speed"]

    return (
        f"City: {city}, {country}\n"
        f"Temperature: {temp}°C (feels like {feels_like}°C)\n"
        f"Condition: {description}\n"
        f"Humidity: {humidity}%\n"
        f"Wind Speed: {wind_speed} m/s"
    )


def ask_claude(user_question: str, weather_info: str) -> str:
    """Send the weather data and user question to Claude and return the response."""
    system_prompt = (
        "You are a helpful weather assistant. "
        "Use the provided weather data to answer the user's question clearly and concisely."
    )

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=1024,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": f"Weather data:\n{weather_info}\n\nUser question: {user_question}",
            }
        ],
    )
    return message.content[0].text


def main():
    print("=== Weather Agent ===")
    print("Type 'quit' to exit.\n")

    while True:
        city = input("Enter a city name: ").strip()
        if city.lower() == "quit":
            break

        try:
            weather_data = get_weather(city)
            weather_info = format_weather(weather_data)
            print(f"\nWeather fetched for {city}:\n{weather_info}\n")
        except requests.exceptions.HTTPError as e:
            print(f"HTTP Error {e.response.status_code}: {e.response.json().get('message', str(e))}\n")
            continue
        except requests.exceptions.RequestException as e:
            print(f"Network error: {e}\n")
            continue

        question = input("What would you like to know about this weather? ").strip()
        if question.lower() == "quit":
            break

        print("\nAsking Claude...\n")
        answer = ask_claude(question, weather_info)
        print(f"Claude says:\n{answer}\n")
        print("-" * 40 + "\n")


if __name__ == "__main__":
    main()

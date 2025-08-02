from twisted.internet import protocol, reactor, ssl
from datetime import datetime
import requests

# ✅ Joke API function
def get_joke():
    try:
        response = requests.get("https://official-joke-api.appspot.com/random_joke")
        if response.status_code == 200:
            joke = response.json()
            return f"{joke['setup']} - {joke['punchline']}\n"
        else:
            return "Sorry, I couldn't fetch a joke at the moment.\n"
    except requests.exceptions.RequestException as e:
        return f"Error fetching joke: {e}\n"

# ✅ Weather API function
def get_weather(city):
    api_key = "f7440e67f10f3968cca82cf85a1eaf09"  # Your API key
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            return f"The weather in {city} is {desc} with a temperature of {temp}°C.\n"
        else:
            return f"Sorry, I couldn't fetch weather for {city}. Please check the city name.\n"
    except requests.exceptions.RequestException as e:
        return f"Error fetching weather: {e}\n"

# ✅ ChatBot protocol class
class ChatBotProtocol(protocol.Protocol):
    def dataReceived(self, data):
        message = data.decode('utf-8').strip()
        print(f"Client: {message}")
        response = self.processMessage(message)
        self.transport.write(response.encode('utf-8'))

    def processMessage(self, message):
        message_lower = message.lower()
        if "hello" in message_lower:
            return "Hello! How can I assist you?\n"
        elif "time" in message_lower:
            return f"The current time is {datetime.now().strftime('%H:%M:%S')}\n"
        elif "joke" in message_lower:
            return get_joke()
        elif "weather" in message_lower:
            parts = message_lower.split("weather in")
            if len(parts) > 1:
                city = parts[1].strip()
                return get_weather(city)
            else:
                return "Please ask like 'weather in London' to get the weather.\n"
        elif "bye" in message_lower:
            return "Goodbye! Come back soon.\n"
        else:
            return "I'm not sure how to respond to that.\n"

# ✅ Factory to create instances of ChatBot
class ChatBotFactory(protocol.Factory):
    def buildProtocol(self, addr):
        return ChatBotProtocol()

# ✅ SSL Setup and start server
ssl_context = ssl.DefaultOpenSSLContextFactory('server.key', 'server.crt')
reactor.listenSSL(9000, ChatBotFactory(), ssl_context)
print("Twisted ChatBot Server running securely on port 9000...")
reactor.run()

import os
import json
import requests

GEMINI_API_KEY = "AIzaSyBQOcRz4ZPHMokTB6MRnEz7R8h7wWl_2j8"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=" + GEMINI_API_KEY

def speak(text):
    print("Jarvis: " + text)
    os.system("termux-tts-speak " + text)

def ask_gemini(command):
    prompt = 'You are Jarvis, an AI assistant controlling an Android phone. The user said: "' + command + '". Respond with a JSON object like this: {"reply": "what Jarvis should say", "action": "action to perform or none", "value": "any value needed or null"}. Available actions: open_app (value: app name like youtube, whatsapp, chrome, instagram, gmail, maps), search_google (value: search query), take_photo, torch_on, torch_off, get_battery, none. Only respond with valid JSON, nothing else.'
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    response = requests.post(GEMINI_URL, json=body)
    data = response.json()
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    text = text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)

def run_action(action, value):
    urls = {
        "youtube": "https://www.youtube.com",
        "whatsapp": "whatsapp://",
        "chrome": "https://www.google.com",
        "instagram": "https://www.instagram.com",
        "gmail": "https://mail.google.com",
        "maps": "https://maps.google.com",
        "facebook": "https://www.facebook.com",
        "spotify": "https://open.spotify.com",
        "twitter": "https://www.twitter.com"
    }
    if action == "open_app":
        url = urls.get(value.lower(), "")
        if url:
            os.system("termux-open-url " + url)
        else:
            speak("Sorry sir I don't know that app")
    elif action == "search_google":
        url = "https://www.google.com/search?q=" + value.replace(" ", "+")
        os.system("termux-open-url " + url)
    elif action == "take_photo":
        os.system("termux-camera-photo /sdcard/photo.jpg")
        speak("Photo taken sir")
    elif action == "torch_on":
        os.system("termux-torch on")
    elif action == "torch_off":
        os.system("termux-torch off")
    elif action == "get_battery":
        result = os.popen("termux-battery-status").read()
        battery = json.loads(result)
        speak("Battery is at " + str(battery["percentage"]) + " percent sir")

speak("Jarvis is online. How can I help you sir.")

while True:
    command = input("You: ").strip()
    if not command:
        continue
    if command.lower() in ["exit", "stop", "quit"]:
        speak("Goodbye sir")
        break
    try:
        response = ask_gemini(command)
        speak(response["reply"])
        if response["action"] and response["action"] != "none":
            run_action(response["action"], response.get("value", ""))
    except Exception as e:
        speak("Sorry something went wrong")
        print("Error: " + str(e))

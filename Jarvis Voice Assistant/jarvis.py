import speech_recognition as sr
import sounddevice as sd
import numpy as np
import datetime
import webbrowser
import wikipedia
import pywhatkit
import os
import subprocess
import urllib.parse

# ------------ WINDOWS BUILT-IN VOICE ------------
def speak(text):
    print("Jarvis:", text)
    command = f'powershell -Command "Add-Type -AssemblyName System.Speech; ' \
              f'(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak(\'{text}\')"'
    os.system(command)

# ------------ RECORD WITHOUT PYAUDIO ------------
def take_command():
    r = sr.Recognizer()
    duration = 4
    fs = 16000

    print("Listening...")

    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
    sd.wait()

    audio = sr.AudioData(recording.tobytes(), fs, 2)

    try:
        command = r.recognize_google(audio)
        print("You:", command)
        return command.lower()
    except:
        return ""

# ------------ AUTO DETECT APPLICATION ------------
def find_app_exe(app_name):
    app_name = app_name.lower()

    # Try direct launch (if in PATH)
    try:
        subprocess.Popen(app_name)
        return app_name
    except:
        pass

    # Search common install folders
    possible_dirs = [
        r"C:\Program Files",
        r"C:\Program Files (x86)"
    ]

    for base_dir in possible_dirs:
        for root, dirs, files in os.walk(base_dir):
            for file in files:
                if file.lower() == app_name + ".exe":
                    return os.path.join(root, file)

    return None

def open_app(app_name):
    app_name_clean = app_name.strip().lower().replace(" ", "")

    # 1️⃣ Try desktop app
    exe_path = find_app_exe(app_name_clean)
    if exe_path:
        try:
            subprocess.Popen(exe_path)
            speak(f"Opening {app_name}")
            return
        except:
            speak("Unable to open application.")
            return

    # 2️⃣ Try website (.com)
    try:
        url = f"https://www.{app_name_clean}.com"
        speak(f"Opening {app_name} website")
        webbrowser.open(url)
        return
    except:
        pass

    # 3️⃣ Fallback to Google search
    search_url = "https://www.google.com/search?q=" + urllib.parse.quote(app_name)
    speak("Opening search results")
    webbrowser.open(search_url)

def close_app(app_name):
    try:
        process_name = app_name.strip().lower().replace(" ", "") + ".exe"
        subprocess.call(f"taskkill /f /im {process_name}", shell=True)
        speak(f"Closing {app_name}")
    except:
        speak("Unable to close application.")

# ------------ MAIN LOGIC ------------
def run():
    command = take_command()

    if not command:
        return

    if "time" in command:
        speak("Current time is " + datetime.datetime.now().strftime("%I:%M %p"))

    elif command.startswith("open"):
        app_name = command.replace("open", "").strip()
        open_app(app_name)

    elif command.startswith("close"):
        app_name = command.replace("close", "").strip()
        close_app(app_name)

    elif command.startswith("play"):
        song = command.replace("play", "").strip()
        speak("Playing " + song)
        pywhatkit.playonyt(song)

    elif "stop" in command:
        speak("Goodbye")
        exit()

    else:
        try:
            result = wikipedia.summary(command, sentences=1)
            speak(result)
        except:
            speak("I did not understand.")

# ------------ START ------------
speak("Jarvis is ready.")

while True:
    run()
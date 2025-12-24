import speech_recognition as sr
import subprocess
import os
import pygame
import time
from config import VOICE_ID, SPEECH_RATE, LISTENING_TIMEOUT

class VoiceEngine:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        pygame.mixer.init()
        # Ensure temp file exists to avoid initial errors
        self.speech_file = "speech.mp3"

    def speak(self, text):
        """Convert text to speech using Edge TTS (High Quality)."""
        print(f"Jarvis: {text}")
        try:
            # Cleanup previous file if recognized
            if os.path.exists(self.speech_file):
                try:
                    os.remove(self.speech_file)
                except:
                    pass
            
            # Generate Audio
            # Uses 'en-US-ChristopherNeural' (Male) or 'en-US-AriaNeural' (Female)
            # You can change to 'en-IN-PrabhatNeural' for Indian accent if preferred.
            voice = "en-US-BrianNeural" 
            
            command = f'edge-tts --text "{text}" --write-media "{self.speech_file}" --voice {voice}'
            subprocess.run(command, shell=True, check=True)
            
            # Play Audio
            if os.path.exists(self.speech_file):
                pygame.mixer.music.load(self.speech_file)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy(): 
                    pygame.time.Clock().tick(10)
                
                # Unload to release file
                pygame.mixer.music.unload()
        except Exception as e:
            print(f"TTS Error: {e}")

    def listen(self):
        """Listen to microphone input and return text."""
        with sr.Microphone() as source:
            print("Listening...")
            self.recognizer.adjust_for_ambient_noise(source)
            try:
                audio = self.recognizer.listen(source, timeout=LISTENING_TIMEOUT, phrase_time_limit=10)
                print("Recognizing...")
                text = self.recognizer.recognize_google(audio)
                print(f"User: {text}")
                return text.lower()
            except sr.WaitTimeoutError:
                print("Listening timed out.")
                return None
            except sr.UnknownValueError:
                print("Could not understand audio.")
                return None
            except sr.RequestError as e:
                print(f"Could not request results; {e}")
                return None

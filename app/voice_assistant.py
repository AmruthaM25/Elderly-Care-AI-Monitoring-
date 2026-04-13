import speech_recognition as sr
import pyttsx3
import threading
import time
import os
from datetime import datetime
from .models import db, VoiceInteraction, Reminder, User
import re

class VoiceAssistant:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Initialize text-to-speech engine
        self.tts_engine = pyttsx3.init()
        
        # Configure TTS settings
        self.tts_engine.setProperty('rate', int(os.getenv('TTS_RATE', 150)))
        voices = self.tts_engine.getProperty('voices')
        if voices:
            self.tts_engine.setProperty('voice', voices[int(os.getenv('TTS_VOICE_ID', 0))].id)
        
        self.is_listening = False
        self.wake_words = ['hello', 'hey', 'assist', 'reminder']
        
    def speak(self, text, user_id=None):
        """Convert text to speech"""
        try:
            print(f"AI Speaking: {text}")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
            
            # Log the interaction
            if user_id:
                self.log_interaction(user_id, 'response', None, text)
                
        except Exception as e:
            print(f"Error in text-to-speech: {e}")
    
    def listen(self, timeout=5, phrase_timeout=1):
        """Listen for voice input"""
        try:
            with self.microphone as source:
                print("Listening...")
                self.recognizer.adjust_for_ambient_noise(source)
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_timeout)
            
            text = self.recognizer.recognize_google(audio)
            print(f"User said: {text}")
            return text.lower()
            
        except sr.RequestError:
            print("Could not request results from speech recognition service")
            return None
        except sr.UnknownValueError:
            print("Could not understand audio")
            return None
        except sr.WaitTimeoutError:
            print("Listening timeout")
            return None
        except Exception as e:
            print(f"Error in speech recognition: {e}")
            return None
    
    def process_command(self, command, user_id):
        """Process voice commands and return appropriate responses"""
        command = command.lower().strip()
        
        # Log the user input
        self.log_interaction(user_id, 'command', command, None)
        
        # Greeting commands
        if any(word in command for word in ['hello', 'hi', 'hey', 'good morning', 'good afternoon']):
            response = self.get_greeting_response(user_id)
            
        # Time and date queries
        elif any(word in command for word in ['time', 'what time', 'clock']):
            response = f"The current time is {datetime.now().strftime('%I:%M %p')}"
            
        elif any(word in command for word in ['date', 'what date', 'today']):
            response = f"Today is {datetime.now().strftime('%A, %B %d, %Y')}"
            
        # Reminder commands
        elif 'reminder' in command:
            if 'add' in command or 'create' in command:
                response = "What would you like me to remind you about?"
            elif 'list' in command or 'show' in command:
                response = self.get_reminders_response(user_id)
            else:
                response = "You can ask me to add a reminder or show your current reminders."
                
        # Medication commands
        elif 'medication' in command or 'medicine' in command or 'pill' in command:
            if 'take' in command or 'taken' in command:
                response = "I've noted that you took your medication. Great job staying on schedule!"
                self.log_medication_taken(user_id)
            else:
                response = self.get_medication_reminder_response(user_id)
                
        # Health status queries
        elif any(word in command for word in ['health', 'feeling', 'wellness']):
            response = "How are you feeling today? You can tell me about any symptoms or concerns."
            
        # Emergency commands
        elif any(word in command for word in ['help', 'emergency', 'fall', 'hurt', 'pain']):
            response = "I'm concerned about you. Do you need me to call someone for help?"
            self.trigger_emergency_check(user_id, command)
            
        # Companion conversation
        elif any(word in command for word in ['lonely', 'talk', 'chat', 'story']):
            response = self.get_companion_response(command)
            
        # Weather (placeholder)
        elif 'weather' in command:
            response = "I'm sorry, I don't have access to weather information right now. You might want to check your local weather app or news."
            
        # Default response
        else:
            response = "I'm sorry, I didn't understand that. You can ask me about time, reminders, medication, or just chat with me."
        
        # Log the AI response
        self.log_interaction(user_id, 'response', command, response)
        
        return response
    
    def get_greeting_response(self, user_id):
        """Generate personalized greeting"""
        try:
            user = User.query.get(user_id)
            name = user.name if user else "there"
            
            hour = datetime.now().hour
            if hour < 12:
                greeting = f"Good morning, {name}!"
            elif hour < 17:
                greeting = f"Good afternoon, {name}!"
            else:
                greeting = f"Good evening, {name}!"
            
            # Add wellness check
            greeting += " How are you feeling today?"
            
            return greeting
        except:
            return "Hello! How are you doing today?"
    
    def get_reminders_response(self, user_id):
        """Get current reminders for the user"""
        try:
            reminders = Reminder.query.filter_by(user_id=user_id, is_active=True).all()
            
            if not reminders:
                return "You don't have any active reminders set up."
            
            response = f"You have {len(reminders)} active reminders: "
            for reminder in reminders[:3]:  # Limit to first 3
                time_str = reminder.time_scheduled.strftime('%I:%M %p')
                response += f"{reminder.title} at {time_str}, "
            
            if len(reminders) > 3:
                response += f"and {len(reminders) - 3} more."
            else:
                response = response.rstrip(', ') + "."
            
            return response
        except:
            return "I'm having trouble accessing your reminders right now."
    
    def get_medication_reminder_response(self, user_id):
        """Get medication reminders"""
        try:
            med_reminders = Reminder.query.filter_by(
                user_id=user_id, 
                reminder_type='medication', 
                is_active=True
            ).all()
            
            if not med_reminders:
                return "You don't have any medication reminders set up."
            
            response = "Your medication schedule: "
            for reminder in med_reminders:
                time_str = reminder.time_scheduled.strftime('%I:%M %p')
                response += f"{reminder.title} at {time_str}, "
            
            return response.rstrip(', ') + ". Remember to take them on time!"
        except:
            return "I'm having trouble accessing your medication schedule."
    
    def get_companion_response(self, command):
        """Generate companion conversation responses"""
        companion_responses = {
            'lonely': "I'm here to keep you company! Would you like to chat about your day, or perhaps hear a fun fact?",
            'talk': "I'd love to chat! What's on your mind today?",
            'story': "I'd be happy to share a story! Here's a cheerful one: A little bird once told me that every sunrise brings new possibilities. What possibilities are you excited about today?",
            'chat': "I'm always here for a good conversation! Tell me about something that made you smile recently."
        }
        
        for key, response in companion_responses.items():
            if key in command:
                return response
        
        return "I'm here to chat whenever you need company. What would you like to talk about?"
    
    def trigger_emergency_check(self, user_id, command):
        """Trigger emergency response protocols"""
        from .emergency import EmergencyHandler
        
        emergency_handler = EmergencyHandler()
        
        # Determine severity based on keywords
        critical_words = ['fall', 'hurt', 'pain', 'can\'t move', 'chest pain', 'help']
        severity = 'high' if any(word in command for word in critical_words) else 'medium'
        
        emergency_handler.trigger_alert(user_id, 'voice_emergency', severity, 
                                       f"Voice emergency detected: {command}")
    
    def log_medication_taken(self, user_id):
        """Log that medication was taken"""
        from .models import ActivityLog
        
        try:
            activity = ActivityLog(
                user_id=user_id,
                activity_type='medication_taken',
                description='User confirmed medication taken via voice',
                confidence_score=0.9
            )
            db.session.add(activity)
            db.session.commit()
        except:
            pass  # Fail silently for logging
    
    def log_interaction(self, user_id, interaction_type, user_input, ai_response, confidence=0.8):
        """Log voice interactions to database"""
        try:
            interaction = VoiceInteraction(
                user_id=user_id,
                interaction_type=interaction_type,
                user_input=user_input,
                ai_response=ai_response,
                confidence_score=confidence
            )
            db.session.add(interaction)
            db.session.commit()
        except Exception as e:
            print(f"Error logging interaction: {e}")
    
    def start_continuous_listening(self, user_id):
        """Start continuous listening in background thread"""
        def listen_loop():
            self.is_listening = True
            while self.is_listening:
                try:
                    command = self.listen(timeout=10)
                    if command and any(wake_word in command for wake_word in self.wake_words):
                        response = self.process_command(command, user_id)
                        self.speak(response, user_id)
                except Exception as e:
                    print(f"Error in continuous listening: {e}")
                time.sleep(1)
        
        thread = threading.Thread(target=listen_loop, daemon=True)
        thread.start()
    
    def stop_listening(self):
        """Stop continuous listening"""
        self.is_listening = False
    
    def give_reminder(self, reminder, user_id):
        """Give voice reminder to user"""
        try:
            message = f"Reminder: {reminder.title}"
            if reminder.description:
                message += f". {reminder.description}"
            
            self.speak(message, user_id)
            
            # Wait for confirmation
            self.speak("Please say 'done' or 'okay' when you've completed this task.", user_id)
            
            # Listen for confirmation (with timeout)
            confirmation = self.listen(timeout=30)
            if confirmation and any(word in confirmation for word in ['done', 'okay', 'finished', 'completed']):
                self.speak("Great! I've marked that as completed.", user_id)
                return True
            else:
                self.speak("I'll remind you again later.", user_id)
                return False
                
        except Exception as e:
            print(f"Error giving voice reminder: {e}")
            return False

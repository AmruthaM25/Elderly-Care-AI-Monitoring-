// ===== ADVANCED VOICE ASSISTANT WITH EMERGENCY DETECTION =====

class EmergencyVoiceAssistant {
    constructor() {
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        this.isListening = false;
        this.isEmergencyMode = false;
        this.emergencyTimeout = null;
        this.voiceAnalyzer = null;
        this.audioContext = null;
        this.currentStream = null;
        
        // Emergency detection settings
        this.emergencyThreshold = 0.8; // Volume threshold for shouting
        this.emergencyWords = [
            'help', 'emergency', 'call', 'pain', 'hurt', 'fall', 'fallen',
            'cant move', 'chest pain', 'dizzy', 'sick', 'bleeding',
            'fire', 'burglar', 'thief', 'accident', 'stroke', 'attack'
        ];
        
        this.distressPatterns = [
            /help\s*me/i,
            /i\s*need\s*help/i,
            /call\s*(someone|family|doctor|911)/i,
            /something\s*wrong/i,
            /cant\s*(breathe|move|get\s*up)/i,
            /having\s*(trouble|pain)/i
        ];
        
        // Voice response settings
        this.emergencyCheckPhrase = "Are you okay? I detected distress in your voice. Please respond within 30 seconds or I will contact your family.";
        this.noResponsePhrase = "No response received. Contacting your emergency contacts now.";
        
        this.initializeVoiceAssistant();
    }
    
    async initializeVoiceAssistant() {
        try {
            // Check for speech recognition support
            if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
                console.warn('Speech recognition not supported');
                return;
            }
            
            // Initialize speech recognition
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.recognition = new SpeechRecognition();
            
            this.recognition.continuous = true;
            this.recognition.interimResults = true;
            this.recognition.lang = 'en-US';
            
            // Set up event listeners
            this.setupRecognitionEvents();
            
            // Initialize audio context for volume analysis
            await this.initializeAudioAnalysis();
            
            console.log('🎤 Emergency Voice Assistant initialized');
            
        } catch (error) {
            console.error('Error initializing voice assistant:', error);
        }
    }
    
    async initializeAudioAnalysis() {
        try {
            this.audioContext = new (window.AudioContext || window.webkitAudioContext)();
            
            // Request microphone permission
            this.currentStream = await navigator.mediaDevices.getUserMedia({ 
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    autoGainControl: true
                }
            });
            
            // Create analyzer for volume detection
            this.voiceAnalyzer = this.audioContext.createAnalyser();
            this.voiceAnalyzer.fftSize = 256;
            
            const source = this.audioContext.createMediaStreamSource(this.currentStream);
            source.connect(this.voiceAnalyzer);
            
            console.log('🔊 Audio analysis initialized for emergency detection');
            
        } catch (error) {
            console.error('Error initializing audio analysis:', error);
        }
    }
    
    setupRecognitionEvents() {
        this.recognition.onstart = () => {
            console.log('🎤 Voice recognition started');
            this.updateVoiceIndicator(true);
        };
        
        this.recognition.onend = () => {
            console.log('🎤 Voice recognition ended');
            this.updateVoiceIndicator(false);
            
            // Restart if still supposed to be listening
            if (this.isListening && !this.isEmergencyMode) {
                setTimeout(() => {
                    if (this.isListening) {
                        this.recognition.start();
                    }
                }, 1000);
            }
        };
        
        this.recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            
            if (event.error !== 'no-speech') {
                this.showNotification('Voice Error', 'Speech recognition encountered an error', 'warning');
            }
        };
        
        this.recognition.onresult = (event) => {
            this.handleVoiceResult(event);
        };
    }
    
    handleVoiceResult(event) {
        let transcript = '';
        let confidence = 0;
        
        // Get the latest result
        for (let i = event.resultIndex; i < event.results.length; i++) {
            const result = event.results[i];
            transcript += result[0].transcript;
            confidence = result[0].confidence;
            
            // Only process final results
            if (result.isFinal) {
                this.processVoiceInput(transcript.trim(), confidence);
            }
        }
        
        // Analyze volume for emergency detection during speech
        this.analyzeVoiceForEmergency(transcript, confidence);
    }
    
    analyzeVoiceForEmergency(transcript, confidence) {
        if (!this.voiceAnalyzer || this.isEmergencyMode) return;
        
        // Get current volume level
        const bufferLength = this.voiceAnalyzer.frequencyBinCount;
        const dataArray = new Uint8Array(bufferLength);
        this.voiceAnalyzer.getByteFrequencyData(dataArray);
        
        // Calculate average volume
        let sum = 0;
        for (let i = 0; i < bufferLength; i++) {
            sum += dataArray[i];
        }
        const avgVolume = sum / bufferLength / 255; // Normalize to 0-1
        
        // Check for emergency conditions
        const isLoudVoice = avgVolume > this.emergencyThreshold;
        const hasEmergencyWords = this.detectEmergencyWords(transcript);
        const hasDistressPattern = this.detectDistressPattern(transcript);
        
        if (isLoudVoice || hasEmergencyWords || hasDistressPattern) {
            console.log(`🚨 Emergency detected: Volume=${avgVolume.toFixed(2)}, Words=${hasEmergencyWords}, Pattern=${hasDistressPattern}`);
            this.triggerEmergencyCheck(transcript, avgVolume);
        }
    }
    
    detectEmergencyWords(transcript) {
        const lowerTranscript = transcript.toLowerCase();
        return this.emergencyWords.some(word => lowerTranscript.includes(word));
    }
    
    detectDistressPattern(transcript) {
        return this.distressPatterns.some(pattern => pattern.test(transcript));
    }
    
    async triggerEmergencyCheck(originalTranscript, volumeLevel) {
        if (this.isEmergencyMode) return;
        
        this.isEmergencyMode = true;
        console.log('🚨 EMERGENCY MODE ACTIVATED');
        
        // Stop normal listening
        if (this.recognition) {
            this.recognition.stop();
        }
        
        // Log the emergency detection
        await this.logEmergencyDetection(originalTranscript, volumeLevel);
        
        // Speak emergency check phrase
        await this.speak(this.emergencyCheckPhrase, true);
        
        // Start emergency listening with timeout
        this.startEmergencyListening();
        
        // Set 30-second timeout
        this.emergencyTimeout = setTimeout(() => {
            this.handleNoEmergencyResponse();
        }, 30000);
        
        // Update UI
        this.showEmergencyAlert();
    }
    
    startEmergencyListening() {
        try {
            // Create new recognition instance for emergency mode
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            const emergencyRecognition = new SpeechRecognition();
            
            emergencyRecognition.continuous = false;
            emergencyRecognition.interimResults = false;
            emergencyRecognition.lang = 'en-US';
            
            emergencyRecognition.onresult = (event) => {
                const response = event.results[0][0].transcript.toLowerCase();
                this.handleEmergencyResponse(response);
            };
            
            emergencyRecognition.onerror = (event) => {
                console.error('Emergency recognition error:', event.error);
                // Continue waiting for response
            };
            
            emergencyRecognition.onend = () => {
                // Restart emergency listening if still in emergency mode
                if (this.isEmergencyMode && this.emergencyTimeout) {
                    setTimeout(() => {
                        if (this.isEmergencyMode) {
                            emergencyRecognition.start();
                        }
                    }, 1000);
                }
            };
            
            emergencyRecognition.start();
            
        } catch (error) {
            console.error('Error starting emergency listening:', error);
        }
    }
    
    handleEmergencyResponse(response) {
        console.log(`Emergency response received: "${response}"`);
        
        // Positive responses (user is okay)
        const okayResponses = [
            'okay', 'ok', 'fine', 'good', 'yes', 'alright', 'all right',
            'i am okay', 'im okay', 'i am fine', 'im fine', 'no problem',
            'false alarm', 'mistake', 'accident', 'sorry'
        ];
        
        const isOkayResponse = okayResponses.some(phrase => response.includes(phrase));
        
        if (isOkayResponse) {
            this.cancelEmergencyMode();
            this.speak("I'm glad you're okay. Emergency mode cancelled.", true);
            this.showNotification('Emergency Cancelled', 'User confirmed they are okay', 'success');
        } else {
            // Ambiguous or concerning response - proceed with emergency
            this.speak("I'm still concerned. Contacting your emergency contacts to be safe.", true);
            this.handleNoEmergencyResponse();
        }
    }
    
    async handleNoEmergencyResponse() {
        console.log('🚨 NO EMERGENCY RESPONSE - CONTACTING FAMILY');
        
        // Cancel timeout
        if (this.emergencyTimeout) {
            clearTimeout(this.emergencyTimeout);
            this.emergencyTimeout = null;
        }
        
        // Speak notification
        await this.speak(this.noResponsePhrase, true);
        
        // Trigger emergency alert
        try {
            const response = await fetch('/api/emergency/panic', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    type: 'voice_emergency_no_response',
                    description: 'Voice emergency detected with no response to safety check'
                })
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.speak("Emergency contacts have been notified. Help is on the way.", true);
                this.showNotification('Emergency Alert Sent', 'Family members have been contacted', 'warning');
            } else {
                this.speak("There was a problem contacting emergency contacts. Please call for help manually.", true);
                this.showNotification('Contact Error', 'Failed to reach emergency contacts', 'error');
            }
            
        } catch (error) {
            console.error('Error contacting emergency contacts:', error);
            this.speak("Please call 911 or your emergency contacts manually.", true);
            this.showNotification('System Error', 'Please call for help manually', 'error');
        }
        
        // Keep in emergency mode for a while
        setTimeout(() => {
            this.cancelEmergencyMode();
        }, 60000); // Cancel after 1 minute
    }
    
    cancelEmergencyMode() {
        console.log('Emergency mode cancelled');
        
        this.isEmergencyMode = false;
        
        if (this.emergencyTimeout) {
            clearTimeout(this.emergencyTimeout);
            this.emergencyTimeout = null;
        }
        
        this.hideEmergencyAlert();
        
        // Resume normal listening if it was active
        if (this.isListening) {
            setTimeout(() => {
                this.startListening();
            }, 2000);
        }
    }
    
    async logEmergencyDetection(transcript, volumeLevel) {
        try {
            const logData = {
                timestamp: new Date().toISOString(),
                type: 'voice_emergency_detection',
                transcript: transcript,
                volume_level: volumeLevel,
                emergency_words: this.detectEmergencyWords(transcript),
                distress_pattern: this.detectDistressPattern(transcript)
            };
            
            // Log to backend
            await fetch('/api/emergency/log', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(logData)
            });
            
        } catch (error) {
            console.error('Error logging emergency detection:', error);
        }
    }
    
    async processVoiceInput(transcript, confidence) {
        if (this.isEmergencyMode) return;
        
        console.log(`Voice input: "${transcript}" (confidence: ${confidence})`);
        
        try {
            const response = await fetch('/api/voice/process', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    command: transcript,
                    confidence: confidence
                })
            });
            
            const result = await response.json();
            
            if (result.success) {
                await this.speak(result.response);
                this.addToConversationLog('user', transcript);
                this.addToConversationLog('ai', result.response);
            }
            
        } catch (error) {
            console.error('Error processing voice input:', error);
            await this.speak("I'm sorry, I couldn't process that request right now.");
        }
    }
    
    async speak(text, isEmergency = false) {
        return new Promise((resolve) => {
            if (this.synthesis.speaking) {
                this.synthesis.cancel();
            }
            
            const utterance = new SpeechSynthesisUtterance(text);
            
            // Emergency speech settings
            if (isEmergency) {
                utterance.rate = 0.9;  // Slightly slower for emergency
                utterance.pitch = 1.1; // Slightly higher pitch for attention
                utterance.volume = 1.0; // Full volume
            } else {
                utterance.rate = 1.0;
                utterance.pitch = 1.0;
                utterance.volume = 0.8;
            }
            
            utterance.onend = () => {
                resolve();
            };
            
            utterance.onerror = (error) => {
                console.error('Speech synthesis error:', error);
                resolve();
            };
            
            this.synthesis.speak(utterance);
            console.log(`🔊 Speaking: "${text}"`);
        });
    }
    
    startListening() {
        if (!this.recognition || this.isEmergencyMode) {
            console.warn('Cannot start listening: recognition not available or in emergency mode');
            return;
        }
        
        this.isListening = true;
        
        try {
            this.recognition.start();
            console.log('🎤 Started continuous voice monitoring');
            this.showNotification('Voice Assistant', 'Listening for voice commands and monitoring for emergencies', 'info');
        } catch (error) {
            console.error('Error starting recognition:', error);
            this.isListening = false;
        }
    }
    
    stopListening() {
        this.isListening = false;
        
        if (this.recognition) {
            this.recognition.stop();
        }
        
        if (this.isEmergencyMode) {
            this.cancelEmergencyMode();
        }
        
        console.log('🎤 Stopped voice monitoring');
    }
    
    updateVoiceIndicator(isActive) {
        const indicators = document.querySelectorAll('.voice-indicator, .status-indicator');
        indicators.forEach(indicator => {
            if (isActive) {
                indicator.classList.add('active');
            } else {
                indicator.classList.remove('active');
            }
        });
    }
    
    showEmergencyAlert() {
        // Create emergency alert overlay
        const alertHTML = `
            <div id="emergencyAlert" class="emergency-alert-overlay">
                <div class="emergency-alert-content">
                    <div class="emergency-icon">
                        <i class="fas fa-exclamation-triangle"></i>
                    </div>
                    <h2>Emergency Mode Active</h2>
                    <p>Detected potential distress. Listening for response...</p>
                    <div class="emergency-countdown">
                        <div class="countdown-circle">
                            <span id="countdownTimer">30</span>
                        </div>
                        <p>Seconds until emergency contacts are called</p>
                    </div>
                    <button class="btn btn-success" onclick="voiceAssistant.cancelEmergencyMode()">
                        <i class="fas fa-check"></i> I'm Okay
                    </button>
                </div>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', alertHTML);
        
        // Start countdown
        this.startCountdown();
    }
    
    startCountdown() {
        let timeLeft = 30;
        const timerElement = document.getElementById('countdownTimer');
        
        const countdown = setInterval(() => {
            timeLeft--;
            if (timerElement) {
                timerElement.textContent = timeLeft;
            }
            
            if (timeLeft <= 0 || !this.isEmergencyMode) {
                clearInterval(countdown);
            }
        }, 1000);
    }
    
    hideEmergencyAlert() {
        const alert = document.getElementById('emergencyAlert');
        if (alert) {
            alert.remove();
        }
    }
    
    addToConversationLog(sender, message) {
        const conversationLog = document.getElementById('conversationLog');
        if (!conversationLog) return;
        
        const messageClass = sender === 'user' ? 'user-message' : 'ai-message';
        const messageHTML = `
            <div class="${messageClass}">
                ${message}
            </div>
        `;
        
        conversationLog.insertAdjacentHTML('beforeend', messageHTML);
        conversationLog.scrollTop = conversationLog.scrollHeight;
    }
    
    showNotification(title, message, type) {
        if (typeof showNotification === 'function') {
            showNotification(title, message, type);
        }
    }
}

// Global voice assistant instance
let voiceAssistant = null;

// Initialize voice assistant when DOM is loaded
function initVoiceAssistant() {
    voiceAssistant = new EmergencyVoiceAssistant();
    console.log('🎤 Emergency Voice Assistant initialized');
}

// Voice chat modal functions
document.addEventListener('DOMContentLoaded', () => {
    const voiceToggle = document.getElementById('voiceToggle');
    const voiceListenBtn = document.getElementById('voiceListenBtn');
    
    if (voiceToggle) {
        voiceToggle.addEventListener('click', () => {
            if (voiceAssistant) {
                if (voiceAssistant.isListening) {
                    voiceAssistant.stopListening();
                    voiceToggle.innerHTML = '<i class="fas fa-microphone"></i><span>Start Voice Assistant</span>';
                } else {
                    voiceAssistant.startListening();
                    voiceToggle.innerHTML = '<i class="fas fa-microphone-slash"></i><span>Stop Voice Assistant</span>';
                }
            }
        });
    }
    
    if (voiceListenBtn) {
        voiceListenBtn.addEventListener('click', () => {
            if (voiceAssistant && !voiceAssistant.isListening) {
                voiceAssistant.startListening();
            }
        });
    }
});

// Add emergency alert styles
const emergencyStyles = document.createElement('style');
emergencyStyles.textContent = `
    .emergency-alert-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(239, 68, 68, 0.95);
        backdrop-filter: blur(10px);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10000;
        animation: emergencyPulse 2s infinite;
    }
    
    .emergency-alert-content {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px);
        border: 2px solid rgba(255, 255, 255, 0.3);
        border-radius: 20px;
        padding: 40px;
        text-align: center;
        max-width: 500px;
        color: white;
    }
    
    .emergency-icon {
        font-size: 4rem;
        color: #fbbf24;
        margin-bottom: 20px;
        animation: emergencyShake 0.5s infinite;
    }
    
    .emergency-alert-content h2 {
        font-size: 2rem;
        margin-bottom: 15px;
        font-weight: 700;
    }
    
    .emergency-countdown {
        margin: 30px 0;
    }
    
    .countdown-circle {
        width: 80px;
        height: 80px;
        border: 4px solid rgba(255, 255, 255, 0.3);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 15px;
        font-size: 2rem;
        font-weight: 700;
        animation: countdownPulse 1s infinite;
    }
    
    @keyframes emergencyPulse {
        0%, 100% { opacity: 0.9; }
        50% { opacity: 1; }
    }
    
    @keyframes emergencyShake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-5px); }
        75% { transform: translateX(5px); }
    }
    
    @keyframes countdownPulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.1); }
    }
`;
document.head.appendChild(emergencyStyles);

console.log('🚨 Advanced Emergency Voice Assistant Ready - Monitoring for distress signals');

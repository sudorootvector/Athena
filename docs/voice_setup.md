# Voice Setup

## Audio Dependencies

### Arch Linux

```bash
sudo pacman -S portaudio alsa-utils pulseaudio pulseaudio-alsa
```

For PipeWire (recommended):
```bash
sudo pacman -S pipewire pipewire-pulse wireplumber
```

## Voice Modes

JARVIS supports three voice modes:

### Text Mode (Default)
- No audio required
- Type commands directly
- Fastest response time
- Set with: `/mode text` or set `VOICE_MODE=text`

### Voice Mode
- Always-listening microphone
- Automatic speech detection
- Voice response
- Set with: `/mode voice` or set `VOICE_MODE=voice`

### Wake Word Mode
- Microphone listens for "Jarvis"
- Records after wake word detected
- Set with: `/mode wake` or set `VOICE_MODE=wake`

## Speech-to-Text

### Google STT (Default)
- Uses Gemini API for transcription
- No additional configuration needed
- Set `STT_PROVIDER=google`

### OpenAI Whisper
- Requires `OPENAI_API_KEY` in `.env`
- Set `STT_PROVIDER=whisper`
- Set `WHISPER_MODEL=whisper-1`

## Text-to-Speech

### pyttsx3 (Default)
- Offline TTS engine
- No additional configuration
- Set `TTS_PROVIDER=pyttsx3`

### Google Cloud TTS
- Requires `google-cloud-texttospeech` package
- Set `TTS_PROVIDER=google`
- High-quality neural voices

### Piper TTS
- Requires `piper-tts` and Piper voice models
- Set `TTS_PROVIDER=piper`
- Fast, offline, good quality

## Wake Word Detection

### Porcupine (Recommended)
- Install: `pip install pvporcupine`
- Get API key from [Picovoice Console](https://console.picovoice.ai/)
- Fast and accurate offline detection

### Keyword Spotting (Fallback)
- Uses energy-based detection
- No additional dependencies
- Less accurate but works without Porcupine

## Troubleshooting

### No microphone detected
- Check: `pactl info`
- Check: `arecord -l`
- Ensure PulseAudio/PipeWire is running

### Audio permission denied
- Add user to `audio` group: `sudo usermod -aG audio $USER`
- Log out and back in

### Microphone not working in voice mode
- Test: `arecord test.wav && aplay test.wav`
- Check volume levels: `pavucontrol`
- Ensure correct input device selected

### TTS not working
- Test: `python -c "import pyttsx3; pyttsx3.init().say('test'); pyttsx3.init().runAndWait()"`
- Install speech-dispatcher: `sudo pacman -S speech-dispatcher`

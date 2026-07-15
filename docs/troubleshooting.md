# Troubleshooting Guide

## Common Issues

### Startup Failure

**Problem**: JARVIS crashes on startup
- Check: `python main.py --debug`
- Verify `.env` file exists and has valid values
- Check Python version: `python3 --version` (needs 3.10+)

### API Key Errors

**Problem**: "API key not valid" or authentication failures
- Verify `GROQ_API_KEY` in `.env`
- Generate key at [Groq Console](https://console.groq.com/keys)
- Ensure the key has access to the selected model (`GROQ_MODEL`)

### Google Auth Issues

**Problem**: Google login fails
- See [google_setup.md](google_setup.md) for detailed setup
- Delete `~/.config/jarvis/google_token.json` and re-authenticate
- Verify OAuth consent screen is properly configured

### Voice Input Not Working

**Problem**: Microphone not responding
```bash
# Test microphone
arecord -d 5 test.wav
aplay test.wav

# Check audio system
pactl info
pulseaudio --check

# Add user to audio group
sudo usermod -aG audio $USER
# Log out and back in
```

### Voice Output Not Working

**Problem**: TTS not speaking
- Test pyttsx3: `python -c "import pyttsx3; engine = pyttsx3.init(); engine.say('Hello'); engine.runAndWait()"`
- Install speech-dispatcher: `sudo pacman -S speech-dispatcher`
- Try switching `TTS_PROVIDER` in `.env`

### Package Import Errors

**Problem**: ImportError on startup
- Activate venv: `source venv/bin/activate`
- Reinstall: `pip install -r requirements.txt`
- Check for missing system libraries

### Database Errors

**Problem**: SQLite errors
- Check permissions on `data/` directory
- Delete and recreate: `rm -rf data/ && mkdir data/`
- Ensure disk is not full

### Memory High Usage

**Problem**: JARVIS using too much RAM
- Reduce `MAX_SHORT_TERM_MEMORY` in config
- Ensure voice is in text mode
- Restart JARVIS periodically

### Groq Rate Limiting

**Problem**: 429 errors from Groq API
- Reduce request frequency
- Groq free tier has rate limits (typically 30 req/min)
- Check [Groq Console](https://console.groq.com/) for your usage
- Consider using `llama-3.1-8b-instant` for faster, cheaper requests

## System-Specific Issues

### Arch Linux

```bash
# Python 3.13 is available
sudo pacman -S python python-pip

# Ensure venv module
python -m venv --help || sudo pacman -S python-virtualenv

# Audio
sudo pacman -S portaudio pulseaudio alsa-utils
```

### GNOME Wayland

```bash
# Screen reader may interfere with audio
gsettings set org.gnome.desktop.a11y.applications screen-reader-enabled false

# Microphone permissions
# Check Settings → Privacy → Microphone
```

## Logs

Check `logs/jarvis.log` for detailed error information:

```bash
# View recent errors
tail -f logs/jarvis.log | grep ERROR

# Full log
less logs/jarvis.log
```

## Getting Help

- Check the README for basic setup
- Review relevant docs in `docs/`
- Open an issue on the repository

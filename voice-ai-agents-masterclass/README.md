# Voice AI Agents Masterclass

Building intelligent voice agents from scratch in ~1 hour. Learn the complete pipeline for voice AI—from audio capture to natural language understanding to speech generation.

## What You'll Learn

- **Voice Agent Architecture**: Understand the STT → NLU → TTS pipeline and real-time design patterns
- **Text-to-Speech (TTS)**: Generate natural-sounding speech using pyttsx3, edge-tts, and HuggingFace models
- **Speech-to-Text (STT)**: Transcribe user speech with SpeechRecognition and Whisper, including voice activity detection
- **Conversational AI**: Build stateful voice agents with context management and turn-taking
- **Production Patterns**: Learn deployment strategies, latency optimization, and real-time architectures
- **Hands-On Projects**: Build and deploy working voice agents with Gradio UIs

## Prerequisites

- Python 3.8 or higher
- Basic understanding of Python and machine learning concepts
- Familiarity with Jupyter notebooks
- No prior voice/audio experience needed

## Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/voice-ai-agents-masterclass.git
cd voice-ai-agents-masterclass

# Install dependencies
pip install -r requirements.txt

# Open the notebook
jupyter notebook notebooks/voice_ai_agents_masterclass.ipynb

# (Optional) Run example scripts
python examples/basic_tts_agent.py
python examples/basic_stt_agent.py
python examples/voice_conversational_agent.py
```

## Notebook Table of Contents

| Section | Topic | Time |
|---------|-------|------|
| 0 | Environment Setup | 5 min |
| 1 | Voice Agent Big Picture | 5 min |
| 2 | Text-to-Speech (TTS) | 10 min |
| 3 | Speech-to-Text (STT) | 10 min |
| 4 | Building Voice Agents | 15 min |
| 5 | Gradio UI & Web Integration | 10 min |
| 6 | Production & Deployment | 5 min |
| 7 | Recap & Next Steps | 3 min |

**Total Time: ~60 minutes**

## Features

- **Zero Dependencies on Paid APIs**: All code uses free services and open-source models
- **Colab-Compatible**: Run directly on Google Colab (free tier) with no setup
- **Progressive Complexity**: Start with simple TTS, build up to conversational agents
- **Production-Ready Patterns**: Learn architectural concepts used in real voice AI systems
- **Interactive Examples**: Gradio UI with live microphone input and audio playback
- **Portable Examples**: Standalone scripts that can be run outside the notebook

## Tech Stack

- **Speech-to-Text**: SpeechRecognition, Faster-Whisper, Silero-VAD
- **Text-to-Speech**: pyttsx3, edge-tts, HuggingFace TTS (facebook/mms-tts or speecht5)
- **Language Models**: Hugging Face Transformers (DialoGPT, TinyLlama)
- **Web UI**: Gradio
- **Audio Processing**: librosa, pydub, scipy
- **Deep Learning**: PyTorch

## Architecture Overview

See [assets/architecture.md](assets/architecture.md) for visual explanations of voice agent architecture, including:
- Voice agent pipeline diagram (text-based)
- Real-time vs batch processing comparison
- Cascaded pipeline vs end-to-end models
- Latency breakdown for production systems

## Example Scripts

### basic_tts_agent.py
Demonstrates offline text-to-speech synthesis with pyttsx3 and edge-tts. No external API calls needed.

```bash
python examples/basic_tts_agent.py
```

### basic_stt_agent.py
Shows how to transcribe audio files and live microphone input using faster-whisper and voice activity detection.

```bash
python examples/basic_stt_agent.py
```

### voice_conversational_agent.py
Complete end-to-end conversational voice agent combining STT, LLM, and TTS. Includes memory management and error handling.

```bash
python examples/voice_conversational_agent.py
```

## Mini Project Ideas for Your Portfolio

1. **Voice-Powered Recipe Assistant**: Ask recipes by voice and get audio instructions
2. **Language Learning Coach**: Practice pronunciation with automated feedback
3. **Voice-Controlled Smart Home Simulator**: Control lights/temperature with voice commands
4. **Customer Service Voice Bot**: Handle FAQ queries with voice interface and retrieval
5. **Voice Journaling App**: Record thoughts, auto-transcribe, and generate sentiment analysis

## Deployment Options

### Hugging Face Spaces
Deploy your Gradio interface for free:
```bash
# Create app.py with your Gradio interface
# Push to Hugging Face Spaces via web UI or CLI
huggingface-cli login
huggingface-cli upload-folder --repo-type=space --repo-id=your-username/voice-agent-space --folder-path=.
```

### LocalTunnel / Ngrok
Share your notebook with Gradio's built-in sharing:
```python
interface.launch(share=True)  # Generates public URL
```

## Learning Resources

- [Hugging Face Audio Course](https://huggingface.co/course/audio)
- [Pipecat: Open Source Voice Agent Framework](https://github.com/pipecat-ai/pipecat)
- [Vocode: Voice AI Framework](https://github.com/vocodedev/vocode-python)
- [LiveKit Agents](https://docs.livekit.io/agents/)
- [Mozilla Common Voice Dataset](https://commonvoice.mozilla.org/)
- [Deepgram Free Tier](https://deepgram.com/pricing)

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Add your changes with clear commit messages
4. Submit a pull request

Ideas for contributions:
- Additional example scripts
- Improvements to model selection
- Documentation enhancements
- New deployment tutorials
- Integration with additional free voices/models

## License

MIT License - see [LICENSE](LICENSE) file for details

## Support & Feedback

- Open an issue on GitHub for bugs or feature requests
- Star the repository if helpful
- Share examples of voice agents you build

---

**Ready to build?** Start with [voice_ai_agents_masterclass.ipynb](notebooks/voice_ai_agents_masterclass.ipynb)

**Questions?** See the FAQ section inside the notebook.

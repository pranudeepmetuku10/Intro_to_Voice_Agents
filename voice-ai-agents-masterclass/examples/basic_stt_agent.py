#!/usr/bin/env python3
"""
Basic STT Agent - Demonstrates speech-to-text transcription
Shows two approaches: SpeechRecognition (cloud) and faster-whisper (local)
Includes Voice Activity Detection for smart endpointing
"""

import os
import sys
import json
from pathlib import Path
from typing import Tuple, List, Dict
import wave


def demonstrate_speechrecognition() -> None:
    """
    Demonstrates SpeechRecognition library with Google's free STT
    Limited to 60 seconds per audio, but good for quick demos
    """
    print("\n[SpeechRecognition - Google Free STT]")
    print("-" * 50)
    
    try:
        import speech_recognition as sr
        
        # Initialize recognizer
        recognizer = sr.Recognizer()
        
        # Create example audio (or load from file)
        print("Note: This would require a .wav file or microphone input")
        print("To test with microphone:")
        print("  1. Uncomment the microphone code below")
        print("  2. Check microphone permissions on your OS")
        
        # Example: Process a WAV file if it exists
        test_file = "sample_audio.wav"
        if os.path.exists(test_file):
            print(f"\nProcessing {test_file}...")
            with sr.AudioFile(test_file) as source:
                audio = recognizer.record(source)
            
            try:
                text = recognizer.recognize_google(audio)
                print(f"Transcription: {text}")
            except sr.UnknownValueError:
                print("Could not understand audio")
            except sr.RequestError as e:
                print(f"Google STT error: {e}")
        else:
            print("(No sample_audio.wav found, skipping file demo)")
        
        # Microphone demo (commented out - requires active microphone)
        print("\nMicrophone demo code (commented out):")
        print("""
        with sr.Microphone() as source:
            print("Listening...")
            audio = recognizer.listen(source, timeout=10)
            
        try:
            text = recognizer.recognize_google(audio)
            print(f"You said: {text}")
        except sr.UnknownValueError:
            print("Could not understand your speech")
        except sr.RequestError as e:
            print(f"Could not request results: {e}")
        """)
        
    except ImportError:
        print("SpeechRecognition not installed. Install with:")
        print("  pip install SpeechRecognition pydub")


def demonstrate_faster_whisper() -> None:
    """
    Demonstrates faster-whisper (OpenAI Whisper optimized with CTransformers)
    Runs locally, no API key needed, supports multiple languages
    """
    print("\n[Faster-Whisper - Local OpenAI Whisper]")
    print("-" * 50)
    
    try:
        from faster_whisper import WhisperModel
        import numpy as np
        
        print("Loading Whisper model (first run ~45MB download)...")
        print("Models: tiny < base < small < medium < large")
        print("Speed:   fast              slow")
        print("Accuracy: low               high")
        
        # Use tiny model for speed (good for demo)
        model = WhisperModel("tiny", device="cpu", compute_type="int8")
        print("Model loaded successfully!")
        
        # Demonstrate with example audio if available
        test_file = "sample_audio.wav"
        if os.path.exists(test_file):
            print(f"\nTranscribing {test_file}...")
            segments, info = model.transcribe(test_file, language="en")
            
            print(f"Language: {info.language} (confidence: {info.language_probability:.2f})")
            print("Transcription:")
            
            for segment in segments:
                print(f"  [{segment.start:.2f}s - {segment.end:.2f}s]: {segment.text}")
        else:
            print("\n(No sample_audio.wav found, showing example output format)")
            print("Expected output:")
            print("  Language: en (confidence: 0.95)")
            print("  [0.00s - 2.50s]: Hello, I am speaking into the microphone")
            print("  [2.50s - 5.00s]: This is a test of the speech recognition system")
        
        # Model comparison info
        print("\nModel Selection Guide:")
        print("  tiny: 39M - Best for: Fast demos, low resource (Colab, phones)")
        print("  base: 74M - Best for: Balance of speed/accuracy")
        print("  small: 244M - Best for: Good accuracy, still reasonably fast")
        print("  medium: 769M - Best for: High accuracy (slower)")
        print("  large: 1550M - Best for: Maximum accuracy (very slow)")
        
    except ImportError:
        print("faster-whisper not installed. Install with:")
        print("  pip install faster-whisper")
    except Exception as e:
        print(f"Error loading Whisper: {e}")
        print("First run requires downloading model (~45MB for 'tiny')")


def demonstrate_vad() -> None:
    """
    Demonstrates Voice Activity Detection using Silero-VAD
    Detects where speech occurs in audio (useful for real-time systems)
    """
    print("\n[Silero-VAD - Voice Activity Detection]")
    print("-" * 50)
    
    try:
        import torch
        
        print("Loading VAD model...")
        # Load pre-trained VAD model
        model, utils = torch.hub.load(
            repo_or_dir='snakers4/silero-vad',
            model='silero_vad',
            force_reload=False,
            onnx=False
        )
        get_speech_ts = utils[0]
        
        print("VAD model loaded!")
        
        # Example usage with audio file
        test_file = "sample_audio.wav"
        if os.path.exists(test_file):
            print(f"\nAnalyzing {test_file} for speech segments...")
            
            import librosa
            wav, sr_rate = librosa.load(test_file, sr=16000)
            
            # Get speech timestamps
            speech_timestamps = get_speech_ts(wav, model, sampling_rate=sr_rate)
            
            print("Speech segments found:")
            for seg in speech_timestamps:
                start = seg['start'] / sr_rate
                end = seg['end'] / sr_rate
                duration = end - start
                print(f"  {start:.2f}s - {end:.2f}s (duration: {duration:.2f}s)")
        else:
            print("(No sample_audio.wav found)")
            print("VAD Usage Pattern:")
            print("""
            import torch
            model, utils = torch.hub.load('snakers4/silero-vad', 'silero_vad')
            get_speech_ts = utils[0]
            
            # On audio array (16kHz, PCM)
            speech_timestamps = get_speech_ts(audio_array, model, sampling_rate=16000)
            
            for seg in speech_timestamps:
                print(f"Speech found: {seg['start']}ms - {seg['end']}ms")
            """)
        
    except ImportError:
        print("Required dependencies not installed:")
        print("  pip install torch torchaudio librosa")
    except Exception as e:
        print(f"Note: {e}")


def compare_stt_approaches() -> None:
    """
    Print comparison table of STT approaches
    """
    print("\n[STT Approaches Comparison]")
    print("-" * 90)
    
    comparison = """
    | Approach | Speed | Accuracy | Requirement | Cost | Language |
    |----------|-------|----------|-------------|------|----------|
    | SpeechRecognition+Google | Good | High | Internet | Free (limited) | Limited |
    | faster-whisper (tiny) | Fast | Medium | None | Free | 99+ languages |
    | faster-whisper (base) | Medium | High | None | Free | 99+ languages |
    | faster-whisper (large) | Slow | Very High | None | Free | 99+ languages |
    
    Recommendations:
    - Need multilingual? Use faster-whisper
    - Android/iOS app? Use SpeechRecognition (cloud API)
    - Privacy critical? Use faster-whisper (on-device)
    - Real-time quality? Use faster-whisper base/small
    """
    print(comparison)


def main() -> None:
    """Main execution"""
    print("\n" + "=" * 80)
    print("VOICE AI AGENTS - BASIC SPEECH-TO-TEXT DEMONSTRATION")
    print("=" * 80)
    
    # SpeechRecognition demo
    demonstrate_speechrecognition()
    
    # Faster-Whisper demo
    demonstrate_faster_whisper()
    
    # VAD demo
    demonstrate_vad()
    
    # Comparison
    compare_stt_approaches()
    
    print("\n" + "=" * 80)
    print("STT Demonstration Complete")
    print("=" * 80)
    
    print("\n[Next Steps]")
    print("1. Generate or download a sample_audio.wav file")
    print("2. Run this script with your audio file present")
    print("3. Explore model sizes for your use case")
    print("4. See voice_conversational_agent.py for full pipeline")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Basic TTS Agent - Demonstrates text-to-speech synthesis
Shows three approaches: pyttsx3, edge-tts, and HuggingFace TTS
"""

import os
import sys
import asyncio
from pathlib import Path
from typing import Optional

# TTS Engines
import pyttsx3
import edge_tts


def demonstrate_pyttsx3() -> None:
    """
    Demonstrates pyttsx3 - offline TTS engine
    Works on all platforms, no internet needed
    """
    print("\n[pyttsx3 - Offline TTS]")
    print("-" * 50)
    
    try:
        engine = pyttsx3.init()
        
        # Set speech rate
        engine.setProperty('rate', 150)
        
        # List available voices
        voices = engine.getProperty('voices')
        print(f"Available voices: {len(voices)}")
        for i, voice in enumerate(voices[:3]):
            print(f"  {i}: {voice.name}")
        
        # Demonstrate voices
        text = "Hello, I am a text-to-speech agent. This is my natural voice."
        
        for i in range(min(2, len(voices))):
            engine.setProperty('voice', voices[i].id)
            print(f"\nUsing voice: {voices[i].name}")
            print(f"Speaking: {text}")
            engine.say(text)
            engine.runAndWait()
            
    except Exception as e:
        print(f"Error: {e}")
        print("Note: pyttsx3 requires espeak on Linux or sapi5 on Windows")


async def demonstrate_edge_tts() -> None:
    """
    Demonstrates edge-tts - Microsoft Edge TTS (free, high-quality)
    Requires internet connection but provides multiple voices and languages
    """
    print("\n[edge-tts - Cloud-based TTS]")
    print("-" * 50)
    
    try:
        # List some available voices
        voices_list = await edge_tts.list_voices()
        print(f"Available voices: {len(voices_list)}")
        
        # Show some English voices
        en_voices = [v for v in voices_list if v['Locale'].startswith('en-')]
        print(f"\nEnglish voices available: {len(en_voices)}")
        for voice in en_voices[:5]:
            print(f"  {voice['ShortName']}: {voice['FriendlyName']}")
        
        # Demonstrate synthesis
        text = "Hello, I am using Microsoft Edge text to speech technology. This voice sounds very natural."
        
        # Female voice
        voice = "en-US-AriaNeural"
        print(f"\nGenerating speech with voice: {voice}")
        print(f"Text: {text}")
        
        output_path = "tts_demo_edge.wav"
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_path)
        print(f"Saved to: {output_path}")
        
        # Male voice
        voice = "en-US-GuyNeural"
        print(f"\nGenerating speech with voice: {voice}")
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save("tts_demo_edge_male.wav")
        print(f"Saved to: tts_demo_edge_male.wav")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Note: edge-tts requires internet connection")


def demonstrate_huggingface_tts() -> None:
    """
    Demonstrates HuggingFace TTS models
    Uses facebook/mms-tts-eng for simple example
    """
    print("\n[HuggingFace TTS - Local neural model]")
    print("-" * 50)
    
    try:
        import torch
        from transformers import pipeline
        import numpy as np
        import scipy.io.wavfile as wavfile
        
        print("Loading TTS model (first time may take a minute)...")
        
        # Use a small, fast TTS model
        tts = pipeline("text-to-speech", model="facebook/mms-tts-eng")
        
        text = "Hello from HuggingFace text to speech. This model is running locally on your machine."
        print(f"Generating speech for: {text}")
        
        speech = tts(text)
        
        # Save output
        output_path = "tts_demo_hf.wav"
        sampling_rate = speech["sampling_rate"]
        waveform = np.array(speech["audio"]).flatten()
        
        # Normalize to 16-bit range
        waveform = (waveform * 32767).astype(np.int16)
        wavfile.write(output_path, sampling_rate, waveform)
        print(f"Saved to: {output_path}")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Note: First run will download model (~200MB)")


def compare_tts_approaches() -> None:
    """
    Print comparison table of TTS approaches
    """
    print("\n[TTS Approaches Comparison]")
    print("-" * 80)
    
    comparison = """
    | Approach | Speed | Quality | Voices | Internet | Setup |
    |----------|-------|---------|--------|----------|-------|
    | pyttsx3  | Fast  | Basic   | Few    | No       | Easy  |
    | edge-tts | Good  | High    | Many   | Yes      | Easy  |
    | HuggingFace | Slow | High  | -      | No       | Medium|
    
    Recommendations:
    - Quick prototype? Use pyttsx3 (offline, instant)
    - Natural sound? Use edge-tts (free, multiple voices)
    - Research? Use HuggingFace (control over model, fine-tune)
    """
    print(comparison)


async def main() -> None:
    """Main execution"""
    print("\n" + "=" * 80)
    print("VOICE AI AGENTS - BASIC TTS DEMONSTRATION")
    print("=" * 80)
    
    # Offline TTS
    demonstrate_pyttsx3()
    
    # Cloud TTS
    try:
        await demonstrate_edge_tts()
    except Exception as e:
        print(f"Skipping edge-tts: {e}")
    
    # HuggingFace TTS
    try:
        demonstrate_huggingface_tts()
    except Exception as e:
        print(f"Skipping HuggingFace TTS: {e}")
    
    # Comparison
    compare_tts_approaches()
    
    print("\n" + "=" * 80)
    print("TTS Demonstration Complete")
    print("=" * 80)


if __name__ == "__main__":
    # Run async demos
    asyncio.run(main())

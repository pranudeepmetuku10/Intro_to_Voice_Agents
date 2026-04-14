#!/usr/bin/env python3
"""
Voice Conversational Agent - Complete end-to-end voice agent
Combines STT + LLM + TTS with conversation history management
"""

import os
import sys
import json
from dataclasses import dataclass, asdict, field
from typing import List, Tuple, Optional
from pathlib import Path
import time


@dataclass
class ConversationTurn:
    """Represents one turn in the conversation"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: float = field(default_factory=time.time)


class VoiceAgent:
    """
    End-to-end voice conversational agent
    
    Pipeline:
    1. User speaks (audio) -> captured
    2. STT: Audio -> Text
    3. LLM: Text + History -> Response
    4. TTS: Response -> Audio
    5. Agent speaks response
    """
    
    def __init__(
        self,
        system_prompt: Optional[str] = None,
        max_history: int = 10,
        use_gpu: bool = False
    ):
        """
        Initialize the voice agent
        
        Args:
            system_prompt: System prompt for LLM personality
            max_history: Max conversation turns to keep in memory
            use_gpu: Use GPU if available
        """
        self.system_prompt = system_prompt or "You are a helpful voice assistant."
        self.max_history: int = max_history
        self.conversation_history: List[ConversationTurn] = []
        self.use_gpu = use_gpu and self._has_gpu()
        
        # Models will be loaded lazily
        self._tts_engine = None
        self._stt_model = None
        self._llm_pipeline = None
        
        print(f"Initializing Voice Agent (GPU: {self.use_gpu})")
    
    def _has_gpu(self) -> bool:
        """Check if GPU is available"""
        try:
            import torch
            return torch.cuda.is_available()
        except:
            return False
    
    def load_stt_model(self) -> None:
        """Load speech-to-text model"""
        if self._stt_model is not None:
            return
        
        print("Loading STT model (faster-whisper tiny)...")
        try:
            from faster_whisper import WhisperModel
            device = "cuda" if self.use_gpu else "cpu"
            compute_type = "float16" if self.use_gpu else "int8"
            self._stt_model = WhisperModel("tiny", device=device, compute_type=compute_type)
            print("STT model loaded!")
        except ImportError:
            print("ERROR: faster-whisper not installed")
            print("Install with: pip install faster-whisper")
            raise
    
    def load_tts_engine(self) -> None:
        """Load text-to-speech engine"""
        if self._tts_engine is not None:
            return
        
        print("Loading TTS engine (pyttsx3)...")
        try:
            import pyttsx3
            self._tts_engine = pyttsx3.init()
            self._tts_engine.setProperty('rate', 150)  # Speech rate
            print("TTS engine loaded!")
        except ImportError:
            print("ERROR: pyttsx3 not installed")
            print("Install with: pip install pyttsx3")
            raise
    
    def load_llm_model(self) -> None:
        """Load LLM for generating responses"""
        if self._llm_pipeline is not None:
            return
        
        print("Loading LLM (DialoGPT-small)...")
        try:
            from transformers import pipeline
            device = 0 if self.use_gpu else -1  # -1 for CPU
            self._llm_pipeline = pipeline(
                "conversational",
                model="microsoft/DialoGPT-small",
                device=device
            )
            print("LLM loaded!")
        except ImportError:
            print("ERROR: transformers not installed")
            print("Install with: pip install transformers torch")
            raise
    
    def transcribe_audio(self, audio_path: str) -> str:
        """
        Convert audio file to text using STT
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Transcribed text
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        self.load_stt_model()
        
        print(f"Transcribing: {audio_path}")
        segments, _ = self._stt_model.transcribe(audio_path, language="en")
        
        text = "".join([seg.text for seg in segments]).strip()
        print(f"User: {text}")
        return text
    
    def generate_response(self, user_text: str) -> str:
        """
        Generate LLM response given user text
        
        Args:
            user_text: User's message
            
        Returns:
            Agent's response
        """
        self.load_llm_model()
        
        # Add user message to history
        self.conversation_history.append(ConversationTurn("user", user_text))
        
        # Build conversation for LLM
        from transformers import Conversation
        
        messages = [{"role": "system", "content": self.system_prompt}]
        for turn in self.conversation_history[-self.max_history:]:
            messages.append({"role": turn.role, "content": turn.content})
        
        # Generate response
        conv = Conversation(user_text)
        response = self._llm_pipeline(conv)
        response_text = response.generated_responses[-1]
        
        # Add to history
        self.conversation_history.append(ConversationTurn("assistant", response_text))
        
        # Trim history if too long
        if len(self.conversation_history) > self.max_history * 2:
            self.conversation_history = self.conversation_history[-self.max_history:]
        
        print(f"Agent: {response_text}")
        return response_text
    
    def synthesize_speech(self, text: str, output_path: str = "response.wav") -> str:
        """
        Convert text to speech
        
        Args:
            text: Text to synthesize
            output_path: Output audio file path
            
        Returns:
            Path to generated audio file
        """
        self.load_tts_engine()
        
        print(f"Synthesizing speech...")
        self._tts_engine.say(text)
        self._tts_engine.save_to_file(text, output_path)
        self._tts_engine.runAndWait()
        
        if os.path.exists(output_path):
            print(f"Audio saved to: {output_path}")
        return output_path
    
    def process_voice_input(
        self,
        audio_path: str,
        output_path: str = "response.wav"
    ) -> Tuple[str, str, str]:
        """
        Complete pipeline: Audio -> Text -> Response -> Audio
        
        Args:
            audio_path: Input audio file
            output_path: Output audio file
            
        Returns:
            (transcribed_text, response_text, output_audio_path)
        """
        print("\n" + "=" * 60)
        
        # STT
        user_text = self.transcribe_audio(audio_path)
        
        # LLM
        response_text = self.generate_response(user_text)
        
        # TTS
        output_file = self.synthesize_speech(response_text, output_path)
        
        print("=" * 60)
        
        return user_text, response_text, output_file
    
    def interactive_conversation(self) -> None:
        """
        Start interactive text-based conversation
        (For demo without microphone)
        """
        self.load_llm_model()
        
        print("\nStarting interactive conversation...")
        print("Type 'quit' to exit")
        print("-" * 60)
        
        while True:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() == "quit":
                print("Goodbye!")
                break
            
            if not user_input:
                continue
            
            response = self.generate_response(user_input)
    
    def save_conversation(self, output_path: str) -> None:
        """Save conversation history to JSON"""
        data = {
            "system_prompt": self.system_prompt,
            "turns": [asdict(turn) for turn in self.conversation_history]
        }
        
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Conversation saved to: {output_path}")
    
    def load_conversation(self, input_path: str) -> None:
        """Load conversation history from JSON"""
        with open(input_path, 'r') as f:
            data = json.load(f)
        
        self.system_prompt = data.get("system_prompt", self.system_prompt)
        self.conversation_history = [
            ConversationTurn(**turn) for turn in data.get("turns", [])
        ]
        
        print(f"Loaded {len(self.conversation_history)} conversation turns")
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the current conversation"""
        if not self.conversation_history:
            return "No conversation yet"
        
        summary = f"Conversation ({len(self.conversation_history)} turns):\n"
        for i, turn in enumerate(self.conversation_history[-5:], 1):  # Last 5 turns
            summary += f"{i}. [{turn.role.upper()}] {turn.content[:60]}...\n"
        
        return summary


def main() -> None:
    """Demonstrate the voice agent"""
    print("\n" + "=" * 60)
    print("VOICE AI AGENTS - CONVERSATIONAL AGENT DEMO")
    print("=" * 60)
    
    # Create agent
    system_prompt = "You are a helpful AI assistant. Keep responses concise (1-2 sentences)."
    agent = VoiceAgent(system_prompt=system_prompt, max_history=10)
    
    # Demo 1: Interactive text conversation
    print("\n[Demo 1: Interactive Text Conversation]")
    print("This doesn't require audio files or microphone")
    agent.interactive_conversation()
    
    # Demo 2: Full voice pipeline (with audio file)
    print("\n[Demo 2: Full Voice Pipeline]")
    print("This requires a sample_audio.wav file")
    
    sample_file = "sample_audio.wav"
    if os.path.exists(sample_file):
        try:
            user_text, response_text, audio_file = agent.process_voice_input(sample_file)
            print("\nPipeline Results:")
            print(f"  Input (transcribed): {user_text}")
            print(f"  Output (LLM response): {response_text}")
            print(f"  Audio saved to: {audio_file}")
        except Exception as e:
            print(f"Pipeline error: {e}")
    else:
        print(f"Skipping voice pipeline (no {sample_file} found)")
    
    # Save conversation
    agent.save_conversation("conversation_history.json")
    print(agent.get_conversation_summary())
    
    print("\n" + "=" * 60)
    print("Demo Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()

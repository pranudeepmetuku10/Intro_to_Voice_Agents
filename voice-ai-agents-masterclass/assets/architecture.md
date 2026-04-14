# Voice Agent Architecture

## Voice Agent Pipeline - The Complete Flow

```
USER SPEAKS
    |
    v
[AUDIO CAPTURE]  <- Microphone input (PCM audio, 16kHz)
    |
    v
[VOICE ACTIVITY DETECTION] <- Silero-VAD detects if speech is present
    |                          (prevents processing silence/background noise)
    v
[SPEECH-TO-TEXT (STT)]  <- Convert audio → text
    |                        Whisper: turns audio waveform into words
    |                        Transcription: "How is the weather?"
    v
[NATURAL LANGUAGE UNDERSTANDING] <- Parse user intent
    |                                Sometimes explicit intent classification
    |                                Usually handled by LLM
    v
[LARGE LANGUAGE MODEL (LLM)] <- Generate response
    |                             Input: conversation history + latest user text
    |                             Process: context + prompt → generate tokens
    |                             Output: response text "The weather is sunny and..."
    v
[TEXT-TO-SPEECH (TTS)] <- Convert text → audio
    |                        Synthesize speech from text
    |                        Generate audio waveform
    v
[AUDIO PLAYBACK] <- Speaker output
    |
    v
USER HEARS RESPONSE
```

## Real-Time vs Batch Processing

### BATCH MODE (Simpler, Higher Latency)
```
User speaks
    |
    v
Wait for user to finish → Record entire utterance
    |
    v
Process: STT → LLM → TTS (takes 1-3 seconds)
    |
    v
Play entire response
    |
    v
User hears complete response (2-5 seconds later)
```
- Pros: Simple, accurate (complete context), easy to implement
- Cons: Unnatural long pause, feels robotic
- Use case: IVR, offline assistants, recorded messages

### STREAMING/REAL-TIME MODE (Complex, Low Latency)
```
User starts speaking
    |
    v
Simultaneous processes:
    |--- Stream audio chunks to STT
    |    (generates partial text as user speaks)
    |
    |--- [INTERRUPTION HERE] User can interrupt anytime
    |
    v
STT sends "final" transcription
    |
    v
LLM starts generating response token-by-token
    |--- First token arrives ~500ms
    |--- TTS starts synthesizing from first token
    |
    v
User hears response ~200ms after user stops talking
```
- Pros: Natural conversation (no long wait), feels more human-like
- Cons: Complex (buffering, partial transcripts), needs streaming STT/TTS
- Use case: Real-time voice chat (Discord bots, customer service)

## Cascaded Pipeline vs End-to-End Models

### CASCADED PIPELINE (What we teach)
```
Audio → [STT Model] → Text → [LLM] → Text → [TTS Model] → Audio
```
- Each component is separate, trained independently
- Easy to swap components (use Whisper or Google STT, any LLM)
- Debugging easier (see text at each step)
- Good for production (modular, replaceable)
- Current state of art for most applications

Example:
```
Speech: "How are you?"
    |
    v
Whisper STT: "how are you"
    |
    v
LLM: "I'm doing great! How can I help?"
    |
    v
edge-tts: Audio of "I'm doing great..."
```

### END-TO-END MODELS (Research, emerging)
```
Audio → [Single Neural Network] → Audio
```
- Single model handles Audio → Audio transformation
- Bypass text entirely (avoid STT errors affecting LLM)
- Keeps prosody/emotion from original speaker
- Examples: Vall-E, AudioGPT, Sonic, etc.
- Pros: Lower latency (fewer steps), better emotion transfer
- Cons: Requires huge training data, less interpretable, harder to debug
- Status: Still mostly research, not production-ready

## Comparison Table

| Aspect | Cascaded | End-to-End |
|--------|----------|-----------|
| Components | Separate | Single model |
| Interpretability | High (see text) | Low (black box) |
| Modularity | High (swap parts) | Low (monolithic) |
| Latency | Medium (~1-2s) | Potentially Lower |
| Training Data | Moderate | Huge (100K+ hours) |
| Production Ready | Yes | No (mostly research) |
| Current Standard | Yes | No |

## Latency Breakdown (Production System)

Assuming streaming architecture with ~6 second user utterance:

```
0-6s:     User speaks
          STT processes in near-real-time (300-400ms VAD latency)

6-6.5s:   STT finishes transcription
          LLM receives text and starts generating

6.5-6.8s: LLM generates first token
          TTS starts synthesizing immediately

6.8-7.2s: TTS generates first audio chunk (~200ms audio)
          User hears first words of response

7.2-9.5s: LLM + TTS work in parallel
          User hears complete response while LLM still generating

Total perceived latency: ~800ms-1.2s (feels natural, ~human response time)
```

If using batch mode instead:
- Wait for user to finish: +0s (user finishes at 6s)
- STT: +0.3s → 6.3s
- LLM: +0.5s → 6.8s
- TTS: +0.2s → 7.0s
- Total: 1+ second of dead time before user hears anything (feels slow)

## Voice Agent Types

### 1. Task-Oriented (Slot-Filling)
```
Goal: Extract information to complete a task

Example: Flight booking bot
User: "Book me a flight to London"
    |
    v
Agent identifies slots:
    - From: [missing]
    - To: London [filled]
    - Date: [missing]
    v
Agent asks: "Where are you flying from?"
User: "New York"
    |
    v
Slots updated:
    - From: New York [filled]
    - To: London [filled]
    - Date: [missing]
    v
Agent asks: "What date?"
User: "Next Tuesday"
    v
All slots filled → Book flight

Characteristic: Asks clarifying questions, maintains task state
```

### 2. Open-Domain Chatbot
```
Goal: Natural conversation on any topic

Example: General AI assistant
User: "Tell me about climate change"
    |
    v
LLM generates relevant response (no fixed slots/state)
    v
User: "Can you explain carbon sequestration?"
    |
    v
LLM uses conversation history and general knowledge
    v
No predetermined goal, follows user interest

Characteristic: Flexible, context-aware, uses conversation history
```

### 3. Retrieval-Augmented (RAG-based)
```
Goal: Answer questions based on specific documents/knowledge

Example: Company FAQ bot
User: "What's your return policy?"
    |
    v
[RETRIEVER] searches FAQ database for relevant documents
    v
Retrieves: "Returns accepted within 30 days with receipt"
    |
    v
[LLM] uses retrieved context to answer:
    "Our returns are accepted within 30 days if you have your receipt..."
    v
This prevents hallucinations (LLM can only say what docs contain)

Characteristic: Grounded in knowledge base, factual, retrieval-first
```

## Key Components Explained

### Voice Activity Detection (VAD)
```
Raw audio: [sounds like this: ssshhhhh hee llooo ssshhhhh]
With silero-vad:
    Speech segments:     [hee llooo]
    Non-speech:     [ssshhhhh]

Benefits:
- Don't transcribe silence = save compute, lower costs
- Determine where sentences end (turn-taking in conversation)
- Skip background noise processing
- Know when user has stopped talking
```

### Streaming Transcription
```
Old way (batch):
    Record all audio → Transcribe once → Wait 1 second

New way (streaming):
    Audio chunks arrive:
    Chunk 1 (0-1s):   [he...]
    Chunk 2 (1-2s):   [he llo...]
    Chunk 3 (2-3s):   [he llo wor...]
    Final (3-3.5s):   "hello world"
    
User sees text appearing in real-time (feels responsive)
LLM can start processing early (lower overall latency)
```

### Speaker Diarization (Who said what?)
```
Multi-person conversation:
    Alice: "Hi Bob"
    Bob: "Hi Alice, how are you?"
    Alice: "Good!"

With diarization:
    [ALICE] "Hi Bob"
    [BOB] "Hi Alice, how are you?"
    [ALICE] "Good!"

Use cases:
- Meeting transcription (know who said what)
- Interview transcripts
- Multi-speaker dialogue systems
- Currently not covered in this course (advanced)
```

## Production Architecture Example (High-Level)

```
                        [CLIENT]
                    (Web/Phone/App)
                          |
        WebSocket/HTTP Stream (audio chunks)
                          |
                          v
    ============ [API SERVER] ==============
    |                     |                  |
    v                     v                  v
[STT Worker]      [LLM Worker]         [TTS Worker]
(Whisper)         (HuggingFace)        (edge-tts)
    |                     |                  |
    +--------- Shared Cache ---------+
    |           (Models in RAM)       |
    |      (Speeds up repeated use)   |
    +---------- Database -------+
                 (Conversation
                  History)
    
    Each worker can be scaled independently
    Redis/Message Queue for inter-worker communication
```

## Limitations of Voice AI Today

1. **Accents & Dialects**: STT trained mostly on US English, struggles with others
2. **Background Noise**: Performs poorly without noise suppression
3. **Sarcasm/Tone**: Loses vocal emotion in cascade (audio → text → audio)
4. **Context Length**: LLMs have limited context (can't remember very long conversations)
5. **Holistic Understanding**: No sense of what the user actually wants from tone alone
6. **Real-time Requirements**: Latency budget is tight (users expect <1.5s response)
7. **Cost at Scale**: Running models for millions of users is expensive

## Next Steps: Advanced Topics (Not Covered Here)

- **Multimodal AI**: Combine voice with vision (see user gestures, facial expressions)
- **Emotion Recognition**: Detect user frustration/anger in speech
- **Voice Cloning**: Synthesize speech in the user's own voice
- **Wake Word Detection**: "Alexa", "Hey Google" — low-power always-listening
- **Barge-in/Interruption**: Smart turn-taking (user can interrupt agent mid-speech)
- **Simultaneous Speech**: Handle both speakers talking at once
- **Domain Adaptation**: Fine-tune models for specific industries
- **Federated Learning**: Train on user data without sending it to servers

# server.py — System audio capture + WS stream + HTTP UI (multi-client safe)
import socket, sys, asyncio, struct
from threading import Thread
from flask import Flask, send_from_directory
import sounddevice as sd
import websockets

SAMPLE_RATE = 44100
CHANNELS = 2
BLOCK = 1024
PORT_HTTP = 5001
PORT_WS   = 8765

# ------------------ HTTP SERVER ------------------
app = Flask(__name__)
@app.route('/')
def index():
    return send_from_directory('.', 'client.html')

def get_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except:
        return "127.0.0.1"
    finally:
        s.close()

HOST = get_ip()

# ------------------ AUDIO DEVICE PICK ------------------
def list_devs():
    devs = sd.query_devices()
    print("\n--- Available Audio Devices ---")
    for i, d in enumerate(devs):
        if d['max_input_channels'] > 0:
            print(f"{i}: {d['name']} | inputs: {d['max_input_channels']}")
    return devs

def try_device(idx, channels=CHANNELS):
    """Try to open an audio input device"""
    try:
        print(f"\nAttempting to open device {idx} with {channels} channel(s)...")
        stream = sd.InputStream(
            device=idx, 
            samplerate=SAMPLE_RATE,
            channels=channels, 
            blocksize=BLOCK, 
            dtype="int16"
        )
        stream.start()
        print(f"✓ Successfully opened device {idx}")
        return stream
    except Exception as e:
        print(f"✗ Failed to open device {idx} with {channels} channels: {e}")
        # Try mono if stereo failed
        if channels == 2:
            try:
                print(f"  Trying device {idx} with 1 channel (mono)...")
                stream = sd.InputStream(
                    device=idx, 
                    samplerate=SAMPLE_RATE,
                    channels=1, 
                    blocksize=BLOCK, 
                    dtype="int16"
                )
                stream.start()
                print(f"✓ Successfully opened device {idx} in mono mode")
                return stream
            except Exception as e2:
                print(f"✗ Mono also failed: {e2}")
        return None

devs = list_devs()

# Get input devices
input_devices = [i for i, d in enumerate(devs) if d['max_input_channels'] > 0]

print("\n--- Device Selection ---")
print("For macOS system audio capture, install BlackHole:")
print("  https://github.com/ExistentialAudio/BlackHole")
print("\nOtherwise, select a microphone or input device.\n")

# Try to find BlackHole first (for system audio on macOS)
stream = None
blackhole_candidates = [i for i, d in enumerate(devs) if 'blackhole' in d['name'].lower()]
if blackhole_candidates:
    print("Found BlackHole device(s)!")
    for idx in blackhole_candidates:
        stream = try_device(idx)
        if stream:
            break

# If no BlackHole, try default input device
if not stream:
    try:
        default_input = sd.query_devices(kind='input')
        default_idx = default_input['index'] if isinstance(default_input, dict) else None
        if default_idx is not None:
            print(f"\nUsing default input device: {default_input['name']}")
            stream = try_device(default_idx)
    except:
        pass

# Last resort: try all input devices
if not stream and input_devices:
    print("\nTrying all available input devices...")
    for idx in input_devices:
        stream = try_device(idx)
        if stream:
            break

if not stream:
    print("\n❌ No audio input device could be opened.")
    print("Please ensure you have:")
    print("  1. A working microphone or audio input device")
    print("  2. BlackHole installed (for system audio capture)")
    print("  3. Proper audio permissions granted to Python")
    sys.exit(1)

print(f"\n✓ Audio stream ready!")

# Detect if stream is mono and needs conversion
stream_channels = stream.channels

# ------------------ MULTI-CLIENT WS STREAM ------------------
clients = set()

async def audio_broadcast():
    """Continuously capture audio and send to all clients."""
    import numpy as np
    while True:
        frames, _ = stream.read(BLOCK)
        
        # Convert mono to stereo if needed
        if stream_channels == 1:
            # Duplicate mono channel to create stereo
            stereo_frames = np.column_stack((frames, frames))
            raw = stereo_frames.tobytes()
        else:
            raw = frames.tobytes()

        for ws in list(clients):
            try:
                await ws.send(raw)
            except:
                clients.discard(ws)

        await asyncio.sleep(0)  # let event loop breathe

async def ws_handler(websocket):
    """Client connects – add to client set"""
    clients.add(websocket)
    print("Client connected:", websocket.remote_address)
    try:
        await asyncio.Future()  # keep open
    except:
        pass
    print("Client disconnected:", websocket.remote_address)
    clients.discard(websocket)

async def ws_main():
    print(f"WS: ws://{HOST}:{PORT_WS}")
    server = websockets.serve(ws_handler, "0.0.0.0", PORT_WS, max_size=None)
    await asyncio.gather(server, audio_broadcast())

def http_start():
    print(f"HTTP: http://{HOST}:{PORT_HTTP}")
    app.run(host="0.0.0.0", port=PORT_HTTP)

# ------------------ START ------------------
if __name__ == "__main__":
    Thread(target=http_start, daemon=True).start()
    asyncio.run(ws_main())

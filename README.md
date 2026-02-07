# 🎵 Sync Audio

Stream audio from your computer to multiple devices on the same network in real-time. Perfect for house parties, shared listening sessions, or syncing audio across rooms!

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS-lightgrey.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ Features

- 🔊 **Real-time audio streaming** over local network
- 📱 **Multi-device support** - Connect phones, tablets, laptops
- 🎨 **Beautiful UI** - Modern glassmorphism design
- ⚡ **Low latency** - Optimized WebSocket streaming
- 🖥️ **Cross-platform** - Works on Windows & macOS

## 📸 Preview

The client features a sleek, modern interface with animated visualizations:

- Glass-effect card design
- Animated audio waveform bars
- One-click play/pause functionality
- Real-time connection status

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- All devices must be on the **same WiFi network**

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/sagarthakur00/Sync_Audio-.git
   cd Sync_Audio-
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server**
   ```bash
   python server.py
   ```

4. **Connect from other devices**
   - Open the URL shown in terminal (e.g., `http://192.168.1.3:5001`)
   - Click "Play Stream" to start listening!

## 🎧 Platform-Specific Setup

### Windows
- **WASAPI Loopback** is used automatically for system audio capture
- If it fails, enable **Stereo Mix** in Sound Settings:
  1. Right-click speaker icon → Sounds → Recording tab
  2. Right-click → Show Disabled Devices
  3. Enable "Stereo Mix"

### macOS
- Install **[BlackHole](https://github.com/ExistentialAudio/BlackHole)** for system audio capture
- Without BlackHole, the microphone will be used as input
- If port 5000 is busy (AirPlay), the server uses port 5001

## 📁 Project Structure

```
Sync_Audio/
├── server.py         # Main server (HTTP + WebSocket)
├── client.html       # Web client interface
├── requirements.txt  # Python dependencies
├── README.md         # Documentation
└── sexy audio.bat    # Windows auto-restart script
```

## 🔧 Configuration

Edit these constants in `server.py` to customize:

```python
SAMPLE_RATE = 44100   # Audio sample rate
CHANNELS = 2          # Stereo audio
BLOCK = 1024          # Buffer size
PORT_HTTP = 5001      # Web server port
PORT_WS = 8765        # WebSocket port
```

## 🌐 How It Works

1. **Server** captures system/microphone audio using `sounddevice`
2. Audio is streamed via **WebSocket** to all connected clients
3. **Web Audio API** plays the stream in real-time on client browsers
4. Flask serves the beautiful HTML client interface

## 🛠️ Dependencies

- `Flask` - HTTP server
- `websockets` - Real-time audio streaming
- `sounddevice` - Audio capture
- `numpy` - Audio processing

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Sagar Thakur** - [GitHub](https://github.com/sagarthakur00)

---

<p align="center">
  Made with ❤️ for music lovers everywhere
</p>

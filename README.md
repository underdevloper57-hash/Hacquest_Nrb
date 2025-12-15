# 🏙️ Bangalore Bottleneck Finder

Real-time urban infrastructure monitoring using live APIs and AI.

## 🎯 Features

Monitors 15 key locations across Bangalore and identifies the **Top 3 Bottlenecks** under different conditions:

- **Normal** - Regular operations
- **Rain** - Monsoon/heavy rainfall  
- **Peak** - Rush hour traffic

## 🚀 Quick Start

### Install & Run

**Backend:**
```bash
cd api
pip install -r requirements.txt
python3 main.py  # Runs on :8000
```

**Frontend:**
```bash
npm install
npm run dev  # Runs on :3000
```

Open: `http://localhost:3000`

## 📊 API Endpoints

- `GET /traffic` - Real-time traffic (TomTom API)
- `GET /weather` - Live weather (OpenWeatherMap)
- `GET /water?mode=normal|rain|peak` - Water stress
- `GET /waste?mode=normal|rain|peak` - Waste stress
- `GET /bottlenecks?mode=normal|rain|peak` - Top 3

## 🏗️ Structure

```
/api/          # FastAPI backend
  main.py      # API server
  data/        # Static datasets
  .env         # API keys
/src/          # React frontend
  App.jsx      # Main component
  App.css      # Styles
.env           # Mapbox token
```

## 🔑 Environment

**api/.env:**
```
TOMTOM_API_KEY=your_key
OPENWEATHER_API_KEY=your_key
```

**.env:**
```
VITE_MAPBOX_TOKEN=your_token
```

#!/bin/bash

echo "🚀 Starting Lead-to-Cash Autonomous Agent..."
echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo "⚙️ Setting up environment..."
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.template .env
    echo "⚠️  Please edit .env file with your API keys before running!"
fi

echo "🌟 Launching application..."
streamlit run main.py

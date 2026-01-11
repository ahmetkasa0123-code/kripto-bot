#!/bin/bash
echo "Starting TradingView Webhook Server..."
echo "Installing dependencies..."
pip install -r requirements.txt
echo "---------------------------------------------------"
echo "Server is running on port 8080."
echo "Use ngrok to expose it if you are on localhost:"
echo "ngrok http 8080"
echo "Then use the https URL + /webhook in TradingView"
echo "---------------------------------------------------"
python3 main.py

#!/bin/bash
echo "Starting Webhook Server..."
echo "Ensure you have dependencies installed: pip install -r requirements.txt"
echo "---------------------------------------------------"
echo "Once the server is running, open a NEW terminal and run:"
echo "ngrok http 5001"
echo "---------------------------------------------------"
python3 webhook_server.py

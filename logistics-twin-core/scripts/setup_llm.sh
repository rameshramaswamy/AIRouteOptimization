#!/bin/bash
# Script to provision the Local LLM

echo ">>> Waiting for Ollama to start..."
# Loop until Ollama is responsive
until curl -s -f -o /dev/null "http://localhost:11434"; do
    echo "Waiting for Ollama..."
    sleep 5
done

echo ">>> Ollama is up. Pulling Llama 3 model (this may take a few minutes)..."
# We use the REST API to pull the model
curl -X POST http://localhost:11434/api/pull -d '{"name": "llama3"}'

echo -e "\n>>> Model downloaded. AI Layer is ready."
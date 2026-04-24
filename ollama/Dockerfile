FROM ollama/ollama:latest

# Optional: explicit env tuning
ENV OLLAMA_HOST=0.0.0.0:11434

# Optional CUDA behavior hints (not required, but useful)
ENV NVIDIA_VISIBLE_DEVICES=all
ENV NVIDIA_DRIVER_CAPABILITIES=compute,utility

EXPOSE 11434
FROM ghcr.io/saviornt/comfyui-nvidia-container:latest

# Optional: set working dir explicitly
WORKDIR /ComfyUI

# Environment defaults (can still be overridden by compose)
ENV COMFYUI_EXTRA_ARGS="--force-fp16 --lowvram --preview-method auto"

# Expose port (documentation only, compose handles mapping)
EXPOSE 8181
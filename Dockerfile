FROM python:3.12-slim

# mpv plays the videos; yt-dlp (installed by pip below) resolves YouTube URLs for it.
RUN apt-get update \
    && apt-get install -y --no-install-recommends mpv \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml Readme.md requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src

# Let the OAuth callback server accept connections through the published port.
ENV OAUTH_BIND_ADDR=0.0.0.0 \
    OAUTH_PORT=8080

EXPOSE 8080

CMD ["python", "-m", "src.main"]

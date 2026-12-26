FROM node:24-slim AS web
WORKDIR /app/web
COPY web/package.json web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY data/raw/sources.json /app/data/raw/
COPY web ./
RUN npm run build

FROM python:3.12-slim-trixie

RUN pip install --no-cache-dir --root-user-action=ignore uv==0.14.0
WORKDIR /app
ENV UV_LINK_MODE=copy UV_NO_CACHE=1 HF_HOME=/app/build/huggingface PATH=/app/.venv/bin:$PATH

COPY pyproject.toml uv.lock README.md LICENSE ./
RUN uv sync --locked --no-dev --no-install-project

COPY src/pasalkerja src/pasalkerja
COPY data data
COPY --from=web /app/web/dist web/dist
# The model and the index go into the image, so the service starts in seconds and works offline.
RUN uv sync --locked --no-dev \
    && python -c "from pasalkerja.search.engine import SearchEngine; SearchEngine().semantic"

ENV HF_HUB_OFFLINE=1
RUN useradd --system pasalkerja
USER pasalkerja
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=5s --start-period=60s \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://localhost:8000/health')"]
CMD ["pasalkerja", "serve", "--host", "0.0.0.0"]

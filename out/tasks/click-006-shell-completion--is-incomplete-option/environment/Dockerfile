FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git patch ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
# Starting repository version = upstream baseline commit + ablation patch (see task.toml [metadata]).
RUN git clone https://github.com/pallets/click.git . && git checkout 08b803cf32ceb2ae6a772c62d5da42757a897d44
COPY ablate.patch /tmp/ablate.patch
RUN patch -p1 < /tmp/ablate.patch \
    && rm -rf .git tests docs /tmp/ablate.patch \
    && pip install --no-cache-dir -e . pytest==9.2.0

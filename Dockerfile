FROM python:3.13-slim AS build
WORKDIR /src
RUN pip install --no-cache-dir uv
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY vecrawler ./vecrawler
# Install the versions pinned in uv.lock, the same ones CI tests.
RUN uv export --frozen --no-dev --extra server --no-emit-project -o requirements.txt \
    && pip install --no-cache-dir --prefix=/install -r requirements.txt \
    && pip install --no-cache-dir --prefix=/install --no-deps .

FROM python:3.13-slim
COPY --from=build /install /usr/local
RUN useradd --system --uid 10001 --home-dir /data --create-home vecrawler
USER vecrawler
WORKDIR /data
ENV PYTHONUNBUFFERED=1 \
    VECRAWLER_DB=/data/db.sqlite3 \
    VECRAWLER_DEBUG=false
EXPOSE 8000
VOLUME ["/data"]
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/admin/login/')"
CMD ["sh", "-c", "vecrawler migrate --noinput && exec gunicorn vecrawler.config.wsgi --bind 0.0.0.0:8000"]

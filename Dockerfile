# The review desk. Without Ollama it works with the rules alone.
FROM python:3.13-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -e .
RUN useradd --create-home desk && mkdir -p var && chown desk var
USER desk
EXPOSE 8000
CMD ["wardmatch", "serve", "--host", "0.0.0.0"]

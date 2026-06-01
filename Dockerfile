FROM python:3.12-slim
WORKDIR /app
COPY . /app
RUN python -m pip install --upgrade pip && pip install -e ".[api]"
EXPOSE 8080
CMD ["factorymesh", "serve", "--host", "0.0.0.0", "--port", "8080"]

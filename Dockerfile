FROM python:3.12-slim AS build
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt
COPY service.py .
RUN python -c "import py_compile; py_compile.compile('service.py', cfile='service.pyc', doraise=True)"
FROM python:3.12-slim
COPY --from=build /install /usr/local
WORKDIR /app
COPY --from=build /build/service.pyc .
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["gunicorn","--bind","0.0.0.0:8080","service:application"]

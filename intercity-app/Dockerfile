FROM python:3.12-slim
WORKDIR /app
RUN useradd --create-home --uid 10001 intercity && mkdir -p /app/data && chown intercity:intercity /app/data
COPY --chown=intercity:intercity lab6/booking.py /lab6/booking.py
COPY --chown=intercity:intercity lab12/booking.py /lab12/booking.py
COPY --chown=intercity:intercity intercity-app/server.py intercity-app/policy.py intercity-app/seat_policy.py ./
COPY --chown=intercity:intercity intercity-app/static ./static
USER intercity
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=2)"
CMD ["python","server.py","--host","0.0.0.0"]

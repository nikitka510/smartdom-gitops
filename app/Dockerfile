FROM python:3.12-alpine3.20 AS build
WORKDIR /build
COPY app.py /build/app.py

FROM python:3.12-alpine3.20
ARG APP_VERSION=0.1.0
LABEL org.bstu.course="RSIOT" \
      org.bstu.student.id="230229" \
      org.bstu.variant="15" \
      org.bstu.student.slug="230229-v15"

RUN addgroup -S app && adduser -S app -G app
WORKDIR /app
COPY --from=build /build/app.py /app/app.py
ENV PYTHONUNBUFFERED=1 \
    PORT=8095 \
    APP_VERSION=${APP_VERSION}
USER app
EXPOSE 8095
ENTRYPOINT ["python", "/app/app.py"]

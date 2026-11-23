FROM kxsys/kdb:latest
WORKDIR /app
COPY runner.q .
ENTRYPOINT ["q", "runner.q", "-q"]

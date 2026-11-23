FROM portal.dl.kx.com/kdbx-q:5.0.20261023-rocky9-r1
WORKDIR /app
COPY runner.q .
ENTRYPOINT ["q", "runner.q", "-q"]

FROM rust:1.90.0-slim-bookworm AS rust
FROM golang:1.24.6-bookworm AS go
FROM python:3.12-bookworm
ENV RUSTUP_HOME=/usr/local/rustup PATH=/usr/local/cargo/bin:/usr/local/go/bin:$PATH \
    CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0 CARGO_INCREMENTAL=0 \
    CARGO_BUILD_JOBS=2 GOMAXPROCS=2 GOTELEMETRY=off CGO_ENABLED=1 CARGO_TARGET_DIR=/home/student/target
RUN --mount=type=bind,from=rust,source=/usr/local,target=/rust \
    --mount=type=bind,from=go,source=/usr/local/go,target=/golang \
    --mount=type=bind,source=.,target=/inputs \
    --mount=type=secret,id=roots,required=false \
    set -eu; if [ -s /run/secrets/roots ]; then export SSL_CERT_FILE=/run/secrets/roots PIP_CERT=/run/secrets/roots; fi; \
    cp -a /rust/rustup /usr/local/ && mkdir /usr/local/cargo && cp -a /rust/cargo/bin /usr/local/cargo/ && cp -a /golang /usr/local/go; \
    rustup component add rustfmt clippy && python3 -m pip install --no-cache-dir asyncua==1.1.8; \
    useradd -m -u 10001 student && cp -r /inputs/interactive/harbor /lab && chown -R student /lab; \
    mkdir /runner && cp /inputs/learn/studio/paths.json /inputs/learn/studio/container.py /runner/ && chmod 644 /runner/*; \
    if [ -s /run/secrets/roots ]; then cp /run/secrets/roots /tmp/build-ca && chmod 644 /tmp/build-ca; fi; \
    su -p -s /bin/sh student -c 'set -eu; export HOME=/home/student; if [ -s /tmp/build-ca ]; then export SSL_CERT_FILE=/tmp/build-ca CARGO_HTTP_CAINFO=/tmp/build-ca; fi; \
      cd /lab; cargo fetch --locked; (cd modules && cargo fetch --locked && go mod download); (cd atlas && cargo fetch --locked); \
      export CARGO_NET_OFFLINE=true GOPROXY=off; cargo build --locked --tests --examples --bins; cargo build --locked --manifest-path modules/Cargo.toml --bins; \
      (cd modules && go build ./...); (cd atlas && go test ./s50 && cargo test --locked --no-run --test s50)'; \
    rm -f /tmp/build-ca
ENV CARGO_NET_OFFLINE=true GOPROXY=off GOTOOLCHAIN=local HOME=/home/student
USER student
WORKDIR /lab
ENTRYPOINT ["python3", "/runner/container.py"]

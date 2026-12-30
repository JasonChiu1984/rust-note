# One disposable Jupyter server per reader. No Docker daemon at runtime.
FROM rust:1.90.0-slim-bookworm AS rust
FROM golang:1.24.6-bookworm AS go
FROM python:3.12-bookworm
COPY --from=rust /usr/local/rustup /usr/local/rustup
COPY --from=rust /usr/local/cargo/bin /usr/local/cargo/bin
COPY --from=go /usr/local/go /usr/local/go
ENV RUSTUP_HOME=/usr/local/rustup PATH=/usr/local/cargo/bin:/usr/local/go/bin:$PATH \
    CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0 CARGO_INCREMENTAL=0 \
    CARGO_BUILD_JOBS=2 GOMAXPROCS=2 GOTELEMETRY=off CGO_ENABLED=1 CARGO_TARGET_DIR=/home/student/target
RUN rustup component add rustfmt clippy && \
    pip install --no-cache-dir 'jupyterhub>=4,<6' 'jupyterlab>=4,<5' 'notebook>=7,<8' asyncua==1.1.8 && \
    useradd -m -u 1000 student
ENV HOME=/home/student USER=student
USER student
COPY --chown=1000:1000 interactive/harbor /lab
COPY --chown=1000:1000 learn/studio/labs /lab/labs
WORKDIR /lab
RUN cargo fetch --locked && (cd atlas && cargo fetch --locked) && (cd labs && cargo fetch --locked) && (cd modules && cargo fetch --locked && go mod download)
ENV CARGO_NET_OFFLINE=true GOPROXY=off GOTOOLCHAIN=local
RUN cargo build --locked --tests --examples --bins && cargo clippy --locked --all-targets && \
    cargo build --locked --manifest-path modules/Cargo.toml --bins && (cd modules && go build ./...) && \
    (cd labs && cargo build --locked --bins) && (cd atlas && cargo test --locked --no-run --test s50)
RUN cd modules && go build -mod=readonly -o /home/student/lessons/ ./m03 ./m04 ./m06 ./m09 ./m11 ./m12
# Build the standard library and test harness once. No test outcomes are
# cached: each submitted test still runs under go test -count=1.
RUN cd /lab/atlas && go build ./... && go test -c -o /dev/null ./s50 ./s51
COPY learn/studio/paths.json learn/studio/container.py binder/harbor_lab.py /runner/
ENV HARBOR_ONLINE=1
COPY binder/harbor_lab.json /usr/local/etc/jupyter/jupyter_server_config.d/harbor_lab.json
ENV PYTHONPATH=/runner
WORKDIR /home/student
CMD ["jupyter", "lab", "--ip=0.0.0.0"]

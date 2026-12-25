#!/bin/sh
set -eu
cargo fmt --check
cargo clippy --all-targets --locked -- -D warnings
cargo test --locked
for file in examples/e*.rs; do
    name=$(basename "$file" .rs)
    printf '%s → ' "$name"
    cargo run --quiet --locked --example "$name"
done

#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
docker build -t harbor-class:1 -f learn/studio/Dockerfile .
python3 learn/studio/serve.py

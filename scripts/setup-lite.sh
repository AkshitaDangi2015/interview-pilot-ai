#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
dest="$PWD/web/lite"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=https://huggingface.co/Xenova/all-MiniLM-L6-v2/resolve/751bff37182d3f1213fa05d7196b954e230abad9
curl --retry 2 -fsSL "$base/onnx/model_quantized.onnx" -o "$tmp/model.onnx"
curl --retry 2 -fsSL "$base/vocab.txt" -o "$tmp/vocab.txt"
curl --retry 2 -fsSL https://registry.npmjs.org/onnxruntime-web/-/onnxruntime-web-1.20.1.tgz -o "$tmp/ort.tgz"
tar -xzOf "$tmp/ort.tgz" package/dist/ort.wasm.min.js > "$tmp/ort.wasm.min.js"
tar -xzOf "$tmp/ort.tgz" package/dist/ort-wasm-simd-threaded.mjs > "$tmp/engine.js"
tar -xzOf "$tmp/ort.tgz" package/dist/ort-wasm-simd-threaded.wasm > "$tmp/engine.wasm"
sed 's|web/lite/||' scripts/lite.sha256 | (cd "$tmp" && sha256sum -c -)
cp "$tmp"/{model.onnx,vocab.txt,ort.wasm.min.js,engine.js,engine.wasm} "$dest/"

#!/bin/sh
# llama.cpp server used for the "gpu" config (RTX 3090, 24 GB) and, with the same flags, for the slow llama.cpp-on-Mac run. Set MODEL to the GGUF path.
exec llama-server -m "${MODEL:?set MODEL to Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf}" --alias qwen4-35b-a3b \
  -c 524288 -ngl 999 --fit off --flash-attn on --cache-type-k q4_0 --cache-type-v q4_0 \
  -ot per_layer_token_embd=CPU --parallel 1 -b 256 -ub 64 --jinja \
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --host ${HOST:-127.0.0.1} --port ${PORT:-8080}

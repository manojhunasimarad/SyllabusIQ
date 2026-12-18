#!/usr/bin/env bash
# Run the full M0 benchmark. Usage: ./run_all.sh <book.pdf>   (book text stays local; only counts are printed)
export PYTHONUTF8=1
A=qwen3.5:2b-q4_K_M; B=qwen3.5:4b-q4_K_M
for m in $A $B; do for d in gpu cpu; do python bench_llm.py speed $m $d; done; done
python bench_embeddings.py "$1" embeddinggemma-2:270m nomic-embed-text qwen3-embedding:0.6b
for m in $A $B; do python bench_llm.py stability $m; python bench_llm.py teach $m > /dev/null; python bench_llm.py teach_reason $m > /dev/null; python bench_llm.py latex $m > /dev/null; done

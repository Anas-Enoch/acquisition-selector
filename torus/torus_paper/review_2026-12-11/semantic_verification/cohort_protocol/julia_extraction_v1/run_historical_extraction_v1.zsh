#!/bin/zsh
# TORUS historical Julia extraction, run script v1. Owner directive of 2026-12-12 ("Final Qualification Ruling and Historical
# Extraction Authorisation"). To be run once, by the owner, on the Mac that holds the historical sources.
#
# The two julia commands below are the frozen commands of the cohort protocol (draft v0.1, section 5; unchanged in v0.2),
# with the frozen extraction script v3 (72d3cdc5...). The script evaluates only the `ode = @ODEmodel(...)` block of each file
# and calls no identifiability function. Nothing here writes to bm3_sijl or bm2b_sijl. Everything else in this file only
# records: the argument lists in order, the environment, times, exit codes and output hashes.
set -u
cd /Users/nour/Desktop/Springer/Pathway_Identifiability/github.pathway || exit 1
CP=torus_paper/review_2026-12-11/semantic_verification/cohort_protocol
R=$CP/julia_extraction_v1
S=torus_paper/review_2026-12-11/semantic_verification/fixture_qualification_v3/julia/extract_models.jl
J=$HOME/.juliaup/bin/julia
ENVDIR=$HOME/.julia/environments/v1.13
now() { date -u +%Y-%m-%dT%H:%M:%SZ }

if [[ -e $CP/julia_extraction_bm3.jsonl || -e $CP/julia_extraction_bm2b.jsonl || -e $R/RUN_TIMES.txt ]]; then
  echo "an extraction output or a run record already exists: nothing was run"; exit 2
fi
H=$(shasum -a 256 $S | cut -d' ' -f1)
if [[ $H == 72d3cdc5b5483b6601a5e55b475791b2e822f0684b96bee2e29074115c032976 ]]; then
  echo "extraction script v3 verified"
else
  echo "the extraction script is not the frozen one ($H): nothing was run"; exit 3
fi

{
  echo "environment recorded $(now), before the extraction"
  echo "--- system"; sw_vers; uname -m; sysctl -n machdep.cpu.brand_string; echo "memory bytes $(sysctl -n hw.memsize)"; echo "cpus $(sysctl -n hw.ncpu)"
  echo "--- julia"; echo "binary $J"; $J --version
  echo "JULIA_PROJECT=${JULIA_PROJECT:-unset}"; echo "JULIA_LOAD_PATH=${JULIA_LOAD_PATH:-unset}"; echo "JULIA_DEPOT_PATH=${JULIA_DEPOT_PATH:-unset}"
  echo "--- default environment files (modification time, local time with offset)"
  stat -f "%Sm %N" -t "%Y-%m-%d %H:%M:%S %z" $ENVDIR/Manifest.toml $ENVDIR/Project.toml
  shasum -a 256 $ENVDIR/Manifest.toml $ENVDIR/Project.toml
  echo "--- extraction script"; shasum -a 256 $S
} > $R/ENVIRONMENT_AT_EXTRACTION.txt 2>&1
cp $ENVDIR/Manifest.toml $R/Manifest_v1.13_at_extraction.toml
cp $ENVDIR/Project.toml $R/Project_v1.13_at_extraction.toml

print -l bm3_sijl/BIOMD*.jl > $R/ARGS_bm3.txt
print -l bm2b_sijl/BIOMD*.jl bm2b_sijl/local863/BIOMD*.jl > $R/ARGS_bm2b.txt
echo "arguments: $(wc -l < $R/ARGS_bm3.txt | tr -d ' ') BM3 files, $(wc -l < $R/ARGS_bm2b.txt | tr -d ' ') BM2-B files (local copies included)"

echo "bm3 started $(now)" >> $R/RUN_TIMES.txt
echo "extracting BM3 (450 files expected); this can take several minutes"
/usr/bin/time -l $J --startup-file=no $S $CP/julia_extraction_bm3.jsonl bm3_sijl/BIOMD*.jl > $R/stdout_bm3.txt 2> $R/stderr_bm3.txt
echo "bm3 exit $?" >> $R/RUN_TIMES.txt
echo "bm3 finished $(now)" >> $R/RUN_TIMES.txt

echo "bm2b started $(now)" >> $R/RUN_TIMES.txt
echo "extracting BM2-B (44 files expected)"
/usr/bin/time -l $J --startup-file=no $S $CP/julia_extraction_bm2b.jsonl bm2b_sijl/BIOMD*.jl bm2b_sijl/local863/BIOMD*.jl > $R/stdout_bm2b.txt 2> $R/stderr_bm2b.txt
echo "bm2b exit $?" >> $R/RUN_TIMES.txt
echo "bm2b finished $(now)" >> $R/RUN_TIMES.txt

{
  shasum -a 256 $CP/julia_extraction_bm3.jsonl $CP/julia_extraction_bm2b.jsonl
  wc -l $CP/julia_extraction_bm3.jsonl $CP/julia_extraction_bm2b.jsonl
} > $R/OUTPUT_HASHES.txt 2>&1
echo "--- run times"; cat $R/RUN_TIMES.txt
echo "--- outputs"; cat $R/OUTPUT_HASHES.txt
echo "--- last line of each stdout"; tail -n 1 $R/stdout_bm3.txt $R/stdout_bm2b.txt
echo "finished. No identifiability function was called."

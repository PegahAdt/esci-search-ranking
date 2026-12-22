#!/usr/bin/env bash
# GPU-hours of this project so far: allocated GPUs x wall time of all esci-gpu jobs.
sacct -u "$USER" -S 2026-12-20 --name=esci-gpu -X -n -P -o ElapsedRaw | awk '{s+=$1} END {printf "%.2f GPU-hours of 40\n", s/3600}'

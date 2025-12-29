#!/bin/bash
# Run the advanced metrics calculation in background
# Usage: ./run_background.sh

echo "Starting Advanced Metrics Calculation on GPU..."
nohup /home/heke/.conda/envs/data/bin/python src/7_advanced_metrics_gpu.py > logs/calc_metrics.log 2>&1 &
echo "Job submitted. PID: $!"
echo "Check progress with: tail -f logs/calc_metrics.log"

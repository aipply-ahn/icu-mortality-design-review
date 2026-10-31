#!/bin/bash
# GPT (Codex CLI) reviewer of one round; material passed in the prompt, no shell commands (Codex's sandbox cannot start here).
# Usage: tools/af1_loop/run_gpt.sh additional_file_review/rounds/roundNN
cd /data2/project/ahnbi_c2/paper_EHR_survival_review
~/.conda/envs/web_segmentation/bin/python tools/af1_loop/run_gpt_packed.py "$1" > "$1/gpt_run.txt" 2>&1
echo "exit $?" >> "$1/gpt_run.txt"

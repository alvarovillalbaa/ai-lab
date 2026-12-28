#!/bin/sh
set -eu

export PYTHONPATH="src${PYTHONPATH:+:$PYTHONPATH}"

lab() {
    python3 -B -m lab.cli "$@"
}

lab validate configs/experiments/lab_300m_pretrain_smoke.json
lab validate configs/experiments/lab_300m_pretrain_pilot.json
lab validate configs/experiments/distill_verifier_smoke.json
lab validate configs/experiments/serving_baseten_public.json
lab validate configs/experiments/cpu_smoke.json --profile record
lab estimate-cost configs/experiments/lab_300m_pretrain_pilot.json
lab route pretrain_smoke
lab verify configs/experiments/verification.json
python3 -B -m unittest discover -s tests -v

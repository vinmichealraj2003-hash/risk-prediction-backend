#!/usr/bin/env bash
set -euo pipefail

if [ ! -f "model/student_model.pkl" ]; then
  echo "Missing model/student_model.pkl"
  exit 1
fi

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export FLASK_ENV=development
python app.py &
APP_PID=$!

sleep 2

curl -sS http://127.0.0.1:5000/health
echo

curl -sS -X POST http://127.0.0.1:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"attendance":85,"internal_marks":78,"previous_result":70,"hours_studied":6,"sleep_hours":7,"practice_papers":4,"extracurricular":1}'
echo

kill $APP_PID

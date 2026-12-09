#!/usr/bin/env bash
set -o errexit
pip install -r requirements.txt
python train_interest_model.py
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py shell -c "import sys; from career.models import Domain; sys.exit(0 if Domain.objects.exists() else 1)" || python manage.py loaddata seed_data

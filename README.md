# CYT160 Final Project – IoT Moisture → Elasticsearch (Azure VM)

## What this repo contains
- `code/sim_pub_es.py` – simulator posting moisture data directly to Elasticsearch
- `docs/report.md` – final report text
- `docs/dashboard-notes.md` – steps to make the Kibana dashboard

## How to run (on the VM)
1) Ensure Elasticsearch/Kibana running.
2) Edit `AUTH` password in `code/sim_pub_es.py`.
3) `pip install requests && python3 code/sim_pub_es.py`

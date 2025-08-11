Final Project: IoT Security Monitoring with MQTT, Suricata and ELK
Lab Report Submission

Name: JunLong Wang
Student Number: 176512234 / jwang557

1. Executive Summary

This project implements an end-to-end IoT data ingestion and security monitoring pipeline in a cloud environment.
An Azure VM was deployed to host the Elastic Stack (Elasticsearch + Kibana). Soil moisture sensor data was simulated using a Python script and ingested directly into Elasticsearch. Kibana was used to prepare data views and dashboards for visualization.

Suricata and Filebeat were partially configured for network intrusion detection.

The current setup successfully meets the core project goals of:
•	Deploying a cloud-based ELK stack.
•	Ingesting IoT data.
•	Building a functional dashboard for real-time telemetry.

2. System Architecture

Components:
•	Host machine: macOS (used for SSH and project management)
•	Cloud VM: Azure Ubuntu 22.04 LTS
•	ELK Stack: Elasticsearch + Kibana 8.x
•	IoT Simulation: Python script publishing moisture readings directly to Elasticsearch
•	Planned Security Monitoring: Suricata IDS + Filebeat module for alert ingestion

Data Flow:
1.	Simulated sensor readings generated on VM.
2.	Data POSTed directly to Elasticsearch over HTTP.
3.	Indexed under moisture-YYYY.MM.DD pattern.
4.	Kibana used to query and visualize results.

3. Implementation Steps
3.1. Cloud Setup
# Create Azure VM (Ubuntu 22.04)
az vm create --name ELK-VM --resource-group CYT160 --image Ubuntu2204 --admin-username azureuser --generate-ssh-keys

# Open Kibana port
az vm open-port --port 5601 --resource-group CYT160 --name ELK-VM

3.2. Install Elasticsearch & Kibana

# Install Elastic Stack
sudo apt update
sudo apt install apt-transport-https
wget -qO - https://artifacts.elastic.co/GPG-KEY-elasticsearch | sudo apt-key add -
echo "deb https://artifacts.elastic.co/packages/8.x/apt stable main" | sudo tee -a /etc/apt/sources.list.d/elastic-8.x.list
sudo apt update && sudo apt install elasticsearch kibana

# Enable services
sudo systemctl enable --now elasticsearch
sudo systemctl enable --now kibana

3.3. Simulated IoT Data Ingestion

export ELASTIC_PW='<your_password>'
while true; do
  ts=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  v=$(awk -v min=1.2 -v max=3.0 'BEGIN{srand(); printf "%.3f", min+rand()*(max-min)}')
  pct=$((RANDOM%61+20))
  curl -s -u elastic:$ELASTIC_PW -XPOST \
    "http://127.0.0.1:9200/moisture-$(date +%Y.%m.%d)/_doc" \
    -H 'Content-Type: application/json' \
    -d "{\"device\":\"sim-direct\",\"sensor_type\":\"soil_moisture\",\"raw_voltage_v\":$v,\"moisture_percent\":$pct,\"unit\":\"percent\",\"channel\":0,\"@timestamp\":\"$ts\"}" >/dev/null
  sleep 5
done


Verify data:
curl -s 'http://127.0.0.1:9200/_cat/indices?v' | grep moisture
curl -s 'http://127.0.0.1:9200/moisture-*/_search?size=1&sort=@timestamp:desc' | jq

3.4. Kibana Data View Creation
1.	Go to Stack Management → Data Views
2.	Create new data view:
o	Name: moisture-data
o	Index pattern: moisture-*
o	Time field: @timestamp
3.	Save and proceed to Visualize Library.
3.5. Dashboard Setup
•	Create Line Chart in Lens:
o	X-axis: @timestamp (Date histogram)
o	Y-axis: Average of moisture_percent
o	Split by: device
•	Save dashboard as IoT Moisture Dashboard
4. Planned Next Steps
Configure Filebeat Suricata module:
sudo filebeat modules enable suricata
sudo filebeat setup -e
sudo systemctl restart filebeat

Run attack simulations:
sudo hping3 -S -p 80 -i u10000 -c 200 <VM_IP>
ab -n 200 -c 50 http://<VM_IP>/
sudo nping --tcp --flags SF -p 80 -c 50 <VM_IP>

5. Security Analysis
5.1. Data Security

Currently, simulated IoT moisture readings are injected directly into Elasticsearch using HTTP over the VM’s loopback interface (127.0.0.1).
This prevents interception from external attackers only if the ingestion is done locally. However:
•	If ingestion were performed remotely, HTTP (non-TLS) would expose data to interception and tampering.
•	No authentication is enforced at the ingestion endpoint; anyone with access to the VM could POST malicious data.

Recommendation:
•	Enforce HTTPS/TLS on Elasticsearch.
•	Implement API keys or role-based credentials for ingestion scripts.
•	Validate incoming data format before indexing.
5.2. Threat Detection Capability

The Elastic Stack is fully operational for storing and visualizing telemetry, but no active intrusion detection data is available yet because:
•	Suricata IDS was not fully configured.
•	Filebeat module for Suricata was not enabled.

This means the current system cannot yet:
•	Detect scanning or attack patterns on network ports.
•	Trigger alerts for abnormal traffic behavior.
•	Correlate IoT telemetry with possible security incidents.

Recommendation:
•	Deploy and configure Suricata with a custom local.rules set for IoT-specific attacks (e.g., abnormal MQTT traffic).
•	Use Filebeat to forward eve.json alerts into Elasticsearch for Kibana dashboards.
5.3. Potential Vulnerabilities
•	Kibana exposed publicly on port 5601 without TLS → susceptible to interception of credentials.
•	Elastic superuser password stored in plaintext in shell scripts → risk if VM is compromised.
•	No network segmentation → IoT ingestion and admin dashboards share the same network interface.

Recommendation:
•	Restrict Kibana access to a VPN or whitelisted IPs.
•	Store credentials in a secure vault (Azure Key Vault).
•	Consider separating ingestion and monitoring services onto different network interfaces or VLANs.
5.4. Recommendations for Next Iteration
1.	Security Hardening:
o	Apply Azure NSG rules to limit Kibana and Elasticsearch access.
o	Enable TLS/SSL for both Elasticsearch and Kibana.
2.	Complete IDS Integration:
o	Install Suricata, enable Filebeat Suricata module.
o	Simulate attacks to validate alerting (port scans, malformed packets, HTTP floods).
3.	Dashboard Enhancement:
o	Combine IoT telemetry and IDS alerts into a single Security & Operations Dashboard for correlation.


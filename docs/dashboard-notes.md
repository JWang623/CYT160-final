Kibana → Stack Management → Data Views → Create:
- Index pattern: moisture-*
- Time field: @timestamp
Visualize (Lens):
- X: @timestamp (Date histogram)
- Y: Average(moisture_percent)
- Split by: device
Save as "IoT Moisture Dashboard".

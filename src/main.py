# src/main.py

import data_generation
import etl
import anomaly_detection
import dashboard_export

if __name__ == '__main__':
    data_generation.run()
    etl.run()
    anomaly_detection.run()
    dashboard_export.run()

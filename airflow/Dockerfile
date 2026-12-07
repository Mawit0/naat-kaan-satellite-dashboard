FROM apache/airflow:3.4.0-python3.12

# Re-pinning apache-airflow keeps pip from up/downgrading it while resolving extras.
RUN pip install --no-cache-dir "apache-airflow==3.4.0" "skyfield==1.55"

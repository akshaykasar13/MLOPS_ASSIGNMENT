# Intelligent Monitoring System with MLOps 🚀

## Overview
This project implements an AI-driven monitoring system for Windows EC2 servers using Prometheus, FastAPI, and Machine Learning.

## Features
- ✅ CPU, Memory, Disk Monitoring
- ✅ ML-based Anomaly Detection
- ✅ Drift Detection & Auto Retraining
- ✅ Auto-Healing Windows Services
- ✅ Root Cause Analysis (Event Logs)
- ✅ Slack Alerts (Firing & Resolved)
- ✅ Grafana Dashboards

## Tech Stack
- Prometheus
- Grafana
- FastAPI
- Scikit-learn
- Python
- PowerShell

## How to Run

### 1. Start Prometheus
docker run -d -p 9090:9090 --name prometheus ...

### 2. Start ML API
uvicorn app:app --reload

### 3. Run Monitoring
python monitor.py
import csv
import time

def log_event(symbol, action, confidence):
    with open("events.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([time.time(), symbol, action, confidence])

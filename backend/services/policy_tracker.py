import time, csv

def log_policy(value):
    with open("policy_log.csv","a",newline="") as f:
        csv.writer(f).writerow([time.time(), value])

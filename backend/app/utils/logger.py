import time
import logging

logging.basicConfig(level=logging.INFO)

def log_request(start_time, query, category):
    duration = time.time() - start_time
    logging.info(
        f"Query='{query}' | Category={category} | Latency={duration:.2f}s"
    )

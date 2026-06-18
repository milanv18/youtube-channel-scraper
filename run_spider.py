import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# Create logs directory
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

# Remove old log files
for log_file in LOG_DIR.glob("*.json"):
    log_file.unlink()

# Count APIs
count = 0
while os.getenv(f"YOUTUBE_API_KEY_{count + 1}"):
    count += 1

print(f"Total APIs: {count}")

# Run spider with each API
for i in range(1, count + 1):
    log_file = LOG_DIR / f"api_{i}.json"

    print(f"\nRunning API {i}/{count}")
    print(f"Log File: {log_file}")

    cmd = f"scrapy crawl channels " f"-a api_index={i} " f'-s LOG_FILE="{log_file}"'

    exit_code = os.system(cmd)

    print(f"Spider finished with exit code: {exit_code}")

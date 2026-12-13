#!/usr/bin/env python3
"""
Application Health Checker
Checks HTTP status codes for target URLs and reports whether the app is UP or DOWN.
"""

import logging
import sys
import urllib.error
import urllib.request

DEFAULT_URL = "http://localhost:4499"
TIMEOUT_SECONDS = 5

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)


def check_application(url: str) -> bool:
    """Send an HTTP GET request and evaluate whether the application is UP."""
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as response:
            status_code = response.getcode()
            if 200 <= status_code < 400:
                logging.info(f"Application is UP | URL: {url} | HTTP Status: {status_code}")
                return True
            logging.error(f"Application is DOWN | URL: {url} | HTTP Status: {status_code}")
            return False
    except urllib.error.HTTPError as err:
        logging.error(f"Application is DOWN | URL: {url} | HTTP Error: {err.code}")
        return False
    except (urllib.error.URLError, TimeoutError) as err:
        logging.error(f"Application is DOWN | URL: {url} | Reason: {err}")
        return False


if __name__ == "__main__":
    target_url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    is_up = check_application(target_url)
    sys.exit(0 if is_up else 1)

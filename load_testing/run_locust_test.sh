#!/bin/bash
locust -f locustfile.py --host=http://localhost:8000 --headless -u 1 -r 1 -t 10s > locust_output.log 2>&1

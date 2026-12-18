#!/bin/bash
# Kajal Aggarwal Gallery Sync Script
# Run this every 24 hours via cron

cd /Users/chirusandeeppaleti/Desktop/sampleparallaxgallerypage

# Log output
echo "$(date): Starting sync..." >> sync_log.txt

# Run the Python sync script
python3 sync_cron.py >> sync_log.txt 2>&1

echo "$(date): Sync completed" >> sync_log.txt
echo "---" >> sync_log.txt
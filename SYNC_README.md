# Kajal Aggarwal Gallery Sync Setup

## Overview
This website automatically syncs with kajalaggarwalfan.in/Gallery every 24 hours to fetch new images.

## Files Created

1. **sync_cron.py** - Main Python script that crawls the gallery and updates the website
2. **run_sync.sh** - Shell wrapper script that runs the Python script
3. **sync_log.txt** - Log file showing sync history
4. **backup_*.json** - Automatic backups of synced images

## Cron Job Setup

The sync is configured to run **every day at 3:00 AM**:
```
0 3 * * * /Users/chirusandeeppaleti/Desktop/sampleparallaxgallerypage/run_sync.sh
```

## Manual Sync

To run the sync manually:
```bash
cd /Users/chirusandeeppaleti/Desktop/sampleparallaxgallerypage
python3 sync_cron.py
```

Or use the shell script:
```bash
./run_sync.sh
```

## How It Works

1. **Crawl Phase**: Connects to kajalaggarwalfan.in/Home/getmore AJAX endpoint
2. **Extract Phase**: Parses HTML to extract all image URLs
3. **Update Phase**: Replaces the `allGalleryImages` array in index.html
4. **Backup Phase**: Saves a JSON backup with timestamp

## Monitoring

Check the sync log:
```bash
tail -20 /Users/chirusandeeppaleti/Desktop/sampleparallaxgallerypage/sync_log.txt
```

Check cron job status:
```bash
crontab -l
```

## Troubleshooting

If the sync fails:
1. Check internet connection
2. Verify kajalaggarwalfan.in is accessible
3. Check sync_log.txt for errors
4. Run manually to see detailed output

## Changing Sync Time

To change the sync time, edit the crontab:
```bash
crontab -e
```

Then modify the line (format: minute hour day month weekday):
- `0 3 * * *` = 3:00 AM daily
- `0 */6 * * *` = Every 6 hours
- `0 */12 * * *` = Every 12 hours

## Current Status

- **Last Sync**: Check sync_log.txt
- **Total Images**: 1000 (as of last sync)
- **Next Sync**: 3:00 AM daily
- **Auto-Backup**: Enabled (JSON files)
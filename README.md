# Kajal Aggarwal Parallax Gallery Website

A beautiful parallax gallery website featuring 1000+ images of Kajal Aggarwal, with automatic sync from kajalaggarwalfan.in every 24 hours.

## 🌟 Features

- **1000+ High-Quality Images** - Automatically synced from kajalaggarwalfan.in
- **Random Image Display** - Different images on every page load
- **Infinite Scroll** - Loads more images as you scroll
- **3D Parallax Effects** - Stunning visual animations
- **Auto-Sync** - Updates every 24 hours automatically
- **Sync Dashboard** - Web interface to manage sync settings
- **Responsive Design** - Works on all devices
- **Age Gate** - 18+ verification for glamour content

## 📁 File Structure

```
sampleparallaxgallerypage/
├── index.html          # Main website
├── sync.html           # Sync dashboard
├── server.py           # Custom HTTP server
├── sync_cron.py        # Sync crawler script
├── run_sync.sh         # Cron wrapper script
├── SYNC_README.md      # Sync documentation
├── sync_log.txt        # Sync history log
└── backup_*.json       # Automatic backups
```

## 🚀 Quick Start

### Option 1: Use the Custom Server (Recommended)

```bash
cd /Users/chirusandeeppaleti/Desktop/sampleparallaxgallerypage
python3 server.py
```

Then open:
- **Main Site:** http://localhost:8384/
- **Sync Dashboard:** http://localhost:8384/sync

### Option 2: Use Python HTTP Server

```bash
cd /Users/chirusandeeppaleti/Desktop/sampleparallaxgallerypage
python3 -m http.server 8384
```

Then open:
- **Main Site:** http://localhost:8384/index.html
- **Sync Dashboard:** http://localhost:8384/sync.html

## ⚙️ Sync Dashboard

Access the sync dashboard at **http://localhost:8384/sync** to:

- ✅ View current sync status
- ✅ Change sync frequency
- ✅ Set maximum images
- ✅ Configure backup retention
- ✅ Trigger manual sync
- ✅ View sync logs
- ✅ Reset to defaults

### Sync Frequency Options

- Every day at 3:00 AM (default)
- Every 6 hours
- Every 12 hours
- Every 24 hours
- Custom times (midnight, 6 AM, noon, 6 PM)

## 🔄 Automatic Sync

The website automatically syncs with kajalaggarwalfan.in/Gallery every 24 hours via cron job.

### Current Cron Schedule

```
0 3 * * * /Users/chirusandeeppaleti/Desktop/sampleparallaxgallerypage/run_sync.sh
```

This runs **every day at 3:00 AM**.

### Manual Sync

Run sync manually:
```bash
cd /Users/chirusandeeppaleti/Desktop/sampleparallaxgallerypage
python3 sync_cron.py
```

Or use the shell script:
```bash
./run_sync.sh
```

### Check Sync Status

```bash
tail -20 sync_log.txt
```

### Change Sync Time

Edit crontab:
```bash
crontab -e
```

Modify the line (format: `minute hour day month weekday`):
- `0 3 * * *` = 3:00 AM daily
- `0 */6 * * *` = Every 6 hours
- `0 */12 * * *` = Every 12 hours

## 📊 Current Statistics

- **Total Images:** 1000+
- **Source:** kajalaggarwalfan.in/Gallery
- **Last Sync:** Check sync_log.txt
- **Auto-Backup:** Enabled (JSON files)
- **Sync Frequency:** Every 24 hours (configurable)

## 🎨 Website Sections

1. **Hero Section** - 3D parallax with particles
2. **Gallery** - 1000 random images with infinite scroll
3. **Glamour Collection** - 8 random bold images with reveal effect
4. **3D Carousel** - 6 random images in rotating 3D display
5. **Film Strip** - 40 random images in cinematic scroll

## 🔧 Technical Details

### Image Sources

All images are crawled from:
- **Primary:** kajalaggarwalfan.in/Gallery
- **Backup:** Bing Image Search, DuckDuckGo

### Sync Process

1. **Crawl:** Connect to kajalaggarwalfan.in AJAX endpoint
2. **Extract:** Parse HTML to get image URLs
3. **Update:** Replace `allGalleryImages` array in index.html
4. **Backup:** Save JSON backup with timestamp
5. **Log:** Record sync history

### Browser Compatibility

- ✅ Chrome/Edge (recommended)
- ✅ Firefox
- ✅ Safari
- ✅ Mobile browsers

## 🐛 Troubleshooting

### Sync Fails

1. Check internet connection
2. Verify kajalaggarwalfan.in is accessible
3. Check sync_log.txt for errors
4. Run manually: `python3 sync_cron.py`

### Website Not Loading

1. Check server is running: `python3 server.py`
2. Verify port 8384 is not in use
3. Try refreshing browser cache (Cmd+Shift+R)

### Cron Not Running

1. Check cron job: `crontab -l`
2. Verify script is executable: `chmod +x run_sync.sh`
3. Check system cron is running: `sudo launchctl list | grep cron`

## 📝 License

All images belong to their respective owners. This is a fan-made tribute page.

## 🙏 Credits

- **Images:** kajalaggarwalfan.in
- **Design:** Custom parallax gallery design
- **Development:** Python + JavaScript + CSS

## 📞 Support

For issues or questions:
1. Check SYNC_README.md for sync details
2. Review sync_log.txt for errors
3. Test manual sync with `python3 sync_cron.py`

---

**Enjoy the gallery!** 🎉
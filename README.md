# Reddit Singing Voice Monitor

A locally-run web dashboard that monitors Reddit for posts about singing, vocal health, and voice training.

## What it does

- **Scans Reddit** using the official PRAW library (read-only) for configurable keywords across all subreddits
- **Displays matching posts** in a dashboard with subreddit name, subscriber count, post title (clickable link), author, and age
- **Daily auto-scan** at midnight plus a manual "Scan Now" button
- **Deduplicates** posts across keywords and scans — each Reddit post is stored once
- **Skip** posts that aren't relevant

## Reddit API usage

- Uses **PRAW** (Python Reddit API Wrapper) in **read-only mode** only
- Calls `reddit.subreddit("all").search(keyword, sort="new")` — no write operations
- No posting, voting, commenting, or any other write operations are performed
- Rate limiting is handled automatically by PRAW

## Setup

1. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

2. **Get Reddit API credentials:**
   - Go to https://www.reddit.com/prefs/apps
   - Create a "script" type app
   - Copy the `client_id` (short string under the app name) and `client_secret`

3. **Edit `config.yaml`** with your credentials:
   ```yaml
   reddit:
     client_id: "your_client_id"
     client_secret: "your_client_secret"
   ```

4. **Run:**
   ```
   python -m uvicorn main:app --port 8000
   ```

5. **Open:** http://localhost:8000

## Configuration

Edit `config.yaml`:

| Setting | Description |
|---|---|
| `keywords` | Search terms to monitor |
| `scan.daily_post_limit` | Max new posts to save per scan (default: 20) |
| `scan.scan_time` | Time for daily auto-scan, HH:MM format (default: `00:00`) |

## Tech stack

- **Backend:** Python, FastAPI
- **Database:** SQLite via SQLAlchemy (read-only Reddit data, stored locally)
- **Reddit scanning:** PRAW (read-only)
- **Scheduling:** APScheduler
- **Frontend:** Vanilla JS, no framework

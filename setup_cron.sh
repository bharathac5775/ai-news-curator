#!/bin/bash
# ============================================================
# Cron Job Setup for Daily News Curator
# ============================================================
# This script sets up a cron job to run the news curator
# every morning at 8:00 AM.
#
# Before running:
#   1. Clone this repo and cd into it
#   2. Create a virtual environment:  python3 -m venv venv
#   3. Install dependencies:          pip install -r requirements.txt
#   4. Create a .env file with:       NOVA_ACT_API_KEY=your_api_key_here
#      (Get your key at https://nova.amazon.com/act)
#
# Usage:
#   bash setup_cron.sh          # install the cron job
#   bash setup_cron.sh remove   # remove the cron job
# ============================================================

# Auto-detect project directory (where this script lives)
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON="$PROJECT_DIR/venv/bin/python"
SCRIPT="$PROJECT_DIR/news_curator.py"
LOG_FILE="$PROJECT_DIR/logs/cron.log"
CRON_COMMENT="# daily-news-curator"

# Verify setup before installing
if [ ! -f "$PYTHON" ]; then
    echo "ERROR: Virtual environment not found at $PROJECT_DIR/venv"
    echo "Run: python3 -m venv venv && pip install -r requirements.txt"
    exit 1
fi

if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo "ERROR: .env file not found. Create one with: NOVA_ACT_API_KEY=your_key"
    exit 1
fi

# Load the API key from .env
export $(grep -v '^#' "$PROJECT_DIR/.env" | xargs)

CRON_LINE="0 8 * * * cd $PROJECT_DIR && $PYTHON $SCRIPT >> $LOG_FILE 2>&1 $CRON_COMMENT"

if [ "$1" = "remove" ]; then
    crontab -l 2>/dev/null | grep -v "daily-news-curator" | crontab -
    echo "Cron job removed."
    exit 0
fi

# Add cron job (avoid duplicates)
(crontab -l 2>/dev/null | grep -v "daily-news-curator"; echo "$CRON_LINE") | crontab -

echo "Cron job installed!"
echo "Schedule: Every day at 8:00 AM"
echo "Command:  $PYTHON $SCRIPT"
echo "Logs:     $LOG_FILE"
echo ""
echo "To verify: crontab -l"
echo "To remove: bash setup_cron.sh remove"

# Twitter/X Video Downloader Telegram Bot

A Telegram bot that downloads videos, GIFs, and images from Twitter/X posts with quality selection.

## 🚀 Setup Instructions

### Step 1: Create Telegram Bot

1. Open Telegram and search for **@BotFather**
2. Send `/newbot` command
3. Choose a name (e.g., "Twitter Downloader")
4. Choose a username (e.g., "twitter_dl_bot")
5. **Copy the bot token** (looks like: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Step 2: Install Python

1. Download Python from https://www.python.org/downloads/
2. Install Python (make sure to check "Add to PATH")
3. Verify installation:
   ```bash
   python --version
   ```

### Step 3: Install Dependencies

Open terminal/command prompt in the project folder:

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install python-telegram-bot==20.7
pip install yt-dlp
```

### Step 4: Configure Bot

Open `twitter_bot.py` and replace:
```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
```
With your actual bot token from BotFather.

### Step 5: Run the Bot

```bash
python twitter_bot.py
```

You should see:
```
🤖 Starting Twitter Downloader Bot...
✅ Bot is running...
```

### Step 6: Test Your Bot

1. Open Telegram
2. Search for your bot username
3. Send `/start`
4. Share any Twitter/X link with video
5. Choose quality and download!

## 📋 Features

✅ Download Twitter/X videos
✅ Multiple quality options
✅ Auto-detect best quality
✅ Support for GIFs and images
✅ Clean inline keyboard interface
✅ Progress indicators
✅ Error handling

## 🔧 Troubleshooting

**Bot doesn't respond:**
- Check bot token is correct
- Make sure bot is running
- Check internet connection

**Download fails:**
- Some private/protected tweets may not work
- Videos larger than 50MB can't be sent via Telegram bot
- Try lower quality for large files

**Module not found:**
- Run: `pip install -r requirements.txt`
- Make sure Python is installed correctly

## 📝 Usage Examples

Send any of these link formats:
- `https://twitter.com/username/status/1234567890`
- `https://x.com/username/status/1234567890`
- `https://t.co/shortened_link`

## 🌐 Deploy Online (Optional)

To keep bot running 24/7, deploy on:
- **Heroku** (Free tier available)
- **Railway.app** (Free tier)
- **PythonAnywhere**
- **Your own VPS**

## 💡 Tips

- Bot automatically deletes downloaded files after sending
- Maximum file size: 50MB (Telegram bot limit)
- For larger files, use lower quality
- Bot supports streaming playback

## 📞 Support

If you encounter issues:
1. Check bot token is valid
2. Ensure all dependencies are installed
3. Check Python version (3.8+ required)
4. Read error messages in console

Enjoy your Twitter downloader bot! 🎉

import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
import yt_dlp
import asyncio
from typing import Optional, Dict, Any

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Your bot token from BotFather
BOT_TOKEN = "8289788212:AAHuGNMJql4xmSe6Zd4CQLHOPDlVYYRM2uw"

# Download directory
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message"""
    welcome_text = (
        "🎬 *Social Media Video Downloader Bot*\n\n"
        "Send me links from Twitter/X, Instagram, or YouTube and I'll help you download them!\n\n"
        "📌 *Supported Platforms:*\n"
        "• Twitter/X (videos, GIFs)\n"
        "• Instagram (posts, reels, stories)\n"
        "• YouTube (videos, shorts)\n\n"
        "📋 *How to use:*\n"
        "1. Copy link from any supported platform\n"
        "2. Send it to me\n"
        "3. Choose quality\n"
        "4. Download!\n"
    )
    await update.message.reply_text(welcome_text, parse_mode='Markdown')


async def get_video_info(url: str) -> Optional[Dict[str, Any]]:
    """Get video information and available qualities"""
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False,
        'socket_timeout': 30,
        'retries': 3,
        'fragment_retries': 3,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return info
    except Exception as e:
        logger.error(f"Error extracting info: {e}")
        return None


async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle Twitter/X, Instagram, and YouTube links"""
    url = update.message.text.strip()
    
    # Check if it's a valid link from supported platforms
    supported_domains = [
        'twitter.com', 'x.com', 't.co',  # Twitter/X
        'instagram.com', 'instagr.am',    # Instagram
        'youtube.com', 'youtu.be', 'youtube'  # YouTube
    ]
    
    if not any(domain in url.lower() for domain in supported_domains):
        await update.message.reply_text(
            "⚠️ Please send a valid link!\n\n"
            "*Supported platforms:*\n"
            "• Twitter/X: twitter.com or x.com\n"
            "• Instagram: instagram.com\n"
            "• YouTube: youtube.com or youtu.be",
            parse_mode='Markdown'
        )
        return
    
    # Send processing message
    processing_msg = await update.message.reply_text("🔍 Analyzing link...")
    
    try:
        # Get video info
        info = await get_video_info(url)
        
        if not info:
            await processing_msg.edit_text("❌ Could not process this link. Make sure it contains media.")
            return
        
        # Check if it has video
        formats = info.get('formats', [])
        
        if not formats:
            await processing_msg.edit_text("❌ No downloadable media found in this link.\n\nMake sure the post/video is public and contains media.")
            return
        
        # Store URL in context for callback
        context.user_data['current_url'] = url
        context.user_data['video_info'] = info
        
        # Create quality buttons
        keyboard = []
        
        # Get unique video qualities
        video_formats = {}
        for f in formats:
            if f.get('vcodec') != 'none' and f.get('height'):
                quality = f.get('height')
                if quality and quality not in video_formats:
                    video_formats[quality] = f
        
        # Sort qualities
        sorted_qualities = sorted(video_formats.keys(), reverse=True)
        
        for quality in sorted_qualities:
            keyboard.append([
                InlineKeyboardButton(
                    f"📹 {quality}p", 
                    callback_data=f"download_{quality}"
                )
            ])
        
        # Add best quality option
        keyboard.insert(0, [
            InlineKeyboardButton("⭐ Best Quality", callback_data="download_best")
        ])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Detect platform
        platform = "Video"
        if 'twitter.com' in url or 'x.com' in url:
            platform = "Twitter Video"
        elif 'instagram.com' in url:
            platform = "Instagram Video"
        elif 'youtube.com' in url or 'youtu.be' in url:
            platform = "YouTube Video"
        
        title = info.get('title', platform)
        await processing_msg.edit_text(
            f"✅ *Found:* {title}\n\n"
            f"📊 Available qualities:\n"
            f"Choose quality to download:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        
    except Exception as e:
        logger.error(f"Error handling link: {e}")
        await processing_msg.edit_text(f"❌ Error: {str(e)}")


async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle download callback"""
    query = update.callback_query
    await query.answer()
    
    # Get quality from callback data
    quality = query.data.replace("download_", "")
    url = context.user_data.get('current_url')
    
    if not url:
        await query.edit_message_text("❌ Session expired. Please send the link again.")
        return
    
    # Update message
    msg = await query.edit_message_text(f"⬇️ Downloading in {quality} quality...\n\n⏳ Please wait...")
    
    filename = None
    try:
        # Set download options based on quality
        if quality == "best":
            format_selector = 'best'
        else:
            format_selector = f'bestvideo[height<={quality}]+bestaudio/best[height<={quality}]'
        
        # Generate filename
        import time
        filename = f"{DOWNLOAD_DIR}/video_{update.effective_user.id}_{int(time.time())}.mp4"
        
        ydl_opts = {
            'format': format_selector,
            'outtmpl': filename,
            'merge_output_format': 'mp4',
            'quiet': True,
            'no_warnings': True,
            'socket_timeout': 60,
            'retries': 5,
            'fragment_retries': 5,
            'concurrent_fragment_downloads': 8,  # Increased from 4 to 8
            'http_chunk_size': 10485760,  # 10MB chunks (increased from 1MB)
            'buffer_size': 16384,
            'no_check_certificates': True,
            'prefer_free_formats': True,
        }
        
        # Download video in executor to avoid blocking
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, lambda: download_with_ytdl(url, ydl_opts))
        
        # Check if file exists
        if not os.path.exists(filename):
            await msg.edit_text("❌ Download failed. File not created.")
            return
        
        # Get file size
        file_size = os.path.getsize(filename)
        file_size_mb = file_size / (1024 * 1024)
        
        # Telegram file size limit is 50MB for bots
        if file_size > 50 * 1024 * 1024:
            os.remove(filename)
            await msg.edit_text(
                f"❌ File too large ({file_size_mb:.1f}MB > 50MB).\n"
                "Try a lower quality."
            )
            return
        
        # Send video
        await msg.edit_text(f"📤 Uploading ({file_size_mb:.1f}MB)...")
        
        # Use send_document for faster upload (no processing)
        with open(filename, 'rb') as video_file:
            await context.bot.send_document(
                chat_id=update.effective_chat.id,
                document=video_file,
                filename=f"video_{quality}.mp4",
                caption=f"✅ Downloaded in {quality} quality\n📦 Size: {file_size_mb:.1f}MB\n\n🤖 Join @xtwitterdownloader18_bot",
                read_timeout=300,  # 5 minutes
                write_timeout=300,  # 5 minutes
                connect_timeout=60,
                pool_timeout=60
            )
        
        # Delete local file
        os.remove(filename)
        
        await msg.edit_text("✅ Download complete!")
        
    except asyncio.TimeoutError:
        logger.error("Download timeout")
        await msg.edit_text("❌ Download timed out. The video might be too large or connection is slow.\nTry again or use lower quality.")
        if filename and os.path.exists(filename):
            os.remove(filename)
    except Exception as e:
        logger.error(f"Download error: {e}")
        await msg.edit_text(f"❌ Download failed: Connection timeout or network error.\nPlease try again.")
        if filename and os.path.exists(filename):
            os.remove(filename)


def download_with_ytdl(url: str, opts: dict) -> None:
    """Helper function to download with yt-dlp"""
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors"""
    logger.error(f"Update {update} caused error {context.error}")


def main():
    """Start the bot"""
    print("🤖 Starting Twitter Downloader Bot...")
    
    # Create application with optimized connection settings
    from telegram.ext import ApplicationBuilder
    from telegram.request import HTTPXRequest
    
    # Configure faster HTTP settings
    request = HTTPXRequest(
        connection_pool_size=8,
        read_timeout=300,
        write_timeout=300,
        connect_timeout=60,
        pool_timeout=60
    )
    
    application = ApplicationBuilder().token(BOT_TOKEN).request(request).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    application.add_handler(CallbackQueryHandler(download_video, pattern="^download_"))
    application.add_error_handler(error_handler)
    
    # Start bot
    print("✅ Bot is running...")
    application.run_polling(drop_pending_updates=True)


if __name__ == '__main__':
    main()

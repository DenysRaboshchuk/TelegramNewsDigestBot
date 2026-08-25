# main.py

import asyncio
import logging
from datetime import datetime, timedelta, timezone

import google.generativeai as genai
from telethon.sync import TelegramClient
from telethon.tl.types import Channel
from telegram import Bot
from telegram.error import TelegramError
from telegram.helpers import escape_markdown

from config import (
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_API_ID,
    TELEGRAM_API_HASH,
    GEMINI_API_KEY,
    NEWS_CHANNELS,
    TARGET_GROUP_ID,
    TARGET_TOPIC_ID,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

bot = Bot(token=TELEGRAM_BOT_TOKEN)

telethon_client = TelegramClient("anon", TELEGRAM_API_ID, TELEGRAM_API_HASH)

# Initialize Gemini API
genai.configure(api_key=GEMINI_API_KEY)


# Initialize Gemini model
gemini_model = genai.GenerativeModel("gemini-2.5-flash")


async def get_channel_entity(channel_identifier):
    """Retrieves the channel entity object by its ID or username."""
    try:
        if isinstance(channel_identifier, str) and channel_identifier.startswith("@"):
            return await telethon_client.get_entity(channel_identifier)
        elif isinstance(channel_identifier, (int, str)):
            return await telethon_client.get_entity(int(channel_identifier))
        else:
            logger.warning(f"Unknown channel identifier type: {channel_identifier}")
            return None
    except Exception as e:
        logger.error(f"Error getting channel entity {channel_identifier}: {e}")
        return None


async def scrape_news_from_channels(channels_list):
    """
    Scrapes messages from specified Telegram channels for the last 24 hours.
    """
    all_news_text = []
    yesterday = datetime.now(timezone.utc) - timedelta(days=1)

    logger.info(f"Starting news scraping from channels: {channels_list}")

    for channel_id in channels_list:
        try:
            entity = await get_channel_entity(channel_id)
            if not entity:
                logger.warning(
                    f"Could not find entity for channel: {channel_id}. Skipping."
                )
                continue

            if not isinstance(entity, Channel):
                logger.warning(f"Entity {channel_id} is not a channel. Skipping.")
                continue

            logger.info(
                f"Scraping messages from channel: {entity.title} ({channel_id})"
            )

            async for message in telethon_client.iter_messages(entity, limit=50):
                if message.date and message.date > yesterday and message.text:
                    all_news_text.append(
                        f"Channel: {entity.title}\n{message.text}\n---"
                    )
        except Exception as e:
            logger.error(f"Error scraping news from channel {channel_id}: {e}")

    if not all_news_text:
        logger.info("No new messages found for the last 24 hours.")
        return None

    return "\n\n".join(all_news_text)


async def summarize_text_with_gemini(text):
    """
    Uses the Gemini API to create a concise summary.
    """
    if not text:
        return "No text to summarize."

    prompt = f"""
Summarize the following news from Telegram channels as a list of key points.
Maximum 15 points.
Each point should be clear and concise.
Do not add any introductory or concluding text, other than the list of points itself.

News:
{text}
    """
    logger.info("Sending text for summarization to Gemini API...")
    try:
        response = gemini_model.generate_content(prompt)
        summary = response.text
        logger.info("Received response from Gemini API.")
        return summary
    except Exception as e:
        logger.error(f"Error calling Gemini API: {e}")
        return "Failed to create summary due to API error."


async def send_summary_to_telegram_group(summary_text, chat_id, message_thread_id=None):
    """
    Sends the generated summary to the specified Telegram group or topic.
    """
    if not summary_text:
        logger.warning("No summary text to send.")
        return

    try:
        logger.info(
            f"Sending summary to group {chat_id} (topic: {message_thread_id})..."
        )
        # Escape special Markdown characters
        escaped_summary_text = escape_markdown(summary_text, version=2)
        await bot.send_message(
            chat_id=chat_id,
            text=escaped_summary_text,
            parse_mode="MarkdownV2",
            message_thread_id=message_thread_id,
        )
        logger.info("Summary successfully sent.")
    except TelegramError as e:
        logger.error(
            f"Error sending message to Telegram group {chat_id} (topic: {message_thread_id}): {e}"
        )
    except Exception as e:
        logger.error(f"Unknown error sending message: {e}")


async def daily_news_digest_task():
    """
    Main function that runs when the script is launched.
    """
    logger.info("Starting news collection and summarization task.")
    try:
        # Define time range for the title
        end_time_for_title = datetime.now(timezone.utc)
        start_time_for_title = end_time_for_title - timedelta(
            days=1
        )  # This corresponds to 'yesterday' in scrape_news_from_channels

        # 1. Collect news
        news_content = await scrape_news_from_channels(NEWS_CHANNELS)

        if not news_content:
            logger.info("No news to process. Terminating task.")
            return

        with open("news.txt", "w", encoding="utf-8") as f:
            f.write(news_content)
        logger.info("Collected news saved to news.txt")

        # 2. Analyze and summarize
        summary = await summarize_text_with_gemini(news_content)

        # Format time for the title
        formatted_start_time = start_time_for_title.strftime("%d/%m/%Y %H:%M:%S")
        formatted_end_time = end_time_for_title.strftime("%d/%m/%Y %H:%M:%S")

        # Create the title
        title = f"News for the period {formatted_start_time} - {formatted_end_time}\n\n"

        # Combine title and summary
        final_summary_with_title = title + summary

        with open("results.txt", "w", encoding="utf-8") as f:
            f.write(final_summary_with_title)
        logger.info("Summary saved to results.txt")

        # 3. Send summary
        await send_summary_to_telegram_group(
            final_summary_with_title, TARGET_GROUP_ID, TARGET_TOPIC_ID
        )

    except Exception as e:
        logger.critical(f"Critical error in task: {e}", exc_info=True)
    finally:
        logger.info("Task completed.")


async def main():
    """
    Main function to run the bot.
    """
    logger.info("Starting Telegram bot.")

    await telethon_client.start()
    logger.info("Telethon client connected.")

    await daily_news_digest_task()

    logger.info("Main script operation completed.")

    if telethon_client.is_connected():
        await telethon_client.disconnect()
        logger.info("Telethon client disconnected.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")
    except Exception as e:
        logger.critical(f"Unexpected error running bot: {e}", exc_info=True)
    finally:
        pass

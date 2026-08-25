# TelegramNewsDigestBot

A Python-based Telegram bot designed to keep you updated with daily news summaries from various Telegram channels, powered by Google Gemini AI.

## Features

*   **News Scraping:** Collects messages from a configurable list of Telegram channels (public or private) for the last 24 hours using Telethon.
*   **AI Summarization:** Utilizes the Google Gemini AI API (`gemini-2.5-flash` model) to generate concise summaries (up to 15 key points) from the collected news.
*   **Telegram Integration:** Sends the generated news summaries to a specified Telegram group or a specific topic within a supergroup using `python-telegram-bot`.
*   **Local Storage:** Saves raw collected news to `news.txt` and the final summary to `results.txt` for review.
*   **Configurable:** Easy setup and customization via `config.py`.

## Getting Started

Follow these steps to set up and run your TelegramNewsDigestBot.

### Prerequisites

*   Python 3.8+
*   A Telegram user account (for Telethon scraping)
*   A Telegram bot token (from @BotFather)
*   A Google Gemini API Key (from Google AI Studio)
*   Access to a Telegram group (and optionally a topic ID within it) where the bot will post summaries.

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/YOUR_USERNAME/TelegramNewsDigestBot.git
    cd TelegramNewsDigestBot
    ```
2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv .venv
    # On Windows:
    .\.venv\Scripts\activate
    # On Linux/macOS:
    source ./.venv/bin/activate
    ```
3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

### Configuration

1.  **Create `config.py`:** Copy the `config.py.sample` file and rename it to `config.py`.
    ```bash
    cp config.py.sample config.py
    # On Windows:
    copy config.py.sample config.py
    ```
2.  **Edit `config.py`:** Open `config.py` and fill in your credentials and settings:
    *   `TELEGRAM_BOT_TOKEN`: Your bot token from @BotFather.
    *   `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`: Your API credentials from [my.telegram.org](https://my.telegram.org/).
    *   `GEMINI_API_KEY`: Your API key from [Google AI Studio](https://aistudio.google.com/).
    *   `NEWS_CHANNELS`: A list of Telegram channel usernames (e.g., `'@channel_name'`) or numeric IDs (e.g., `-1001234567890`) to scrape news from.
    *   `TARGET_GROUP_ID`: The numeric ID of your Telegram group where summaries will be posted (e.g., `-1001234567890`).
    *   `TARGET_TOPIC_ID`: (Optional) The numeric ID of a specific topic within your supergroup. If not used, set to `None`. To get a topic ID, forward a message from the topic to `@JsonDumpBot` or `@getidsbot`.


### Running the Bot

Once configured, you can run the bot:
```bash
python main.py
```
The first time you run it, Telethon will prompt you to enter your phone number (associated with your Telegram user account, not the bot token) and a verification code. After successful authorization, a session file (`anon.session`) will be created, and you won't need to re-authorize on subsequent runs.

## How it Works

1.  **Initialization:** Connects to Telegram via Telethon (user account) and initializes the Telegram bot API (bot token) and Gemini API.
2.  **News Scraping:** Fetches messages from configured channels for the past 24 hours.
3.  **Summarization:** Sends the collected news to the Gemini AI model for summarization.
4.  **Output:** Saves the raw news and the AI-generated summary to `news.txt` and `results.txt` respectively.
5.  **Telegram Post:** Sends the formatted summary (with a timestamp header) to the specified Telegram group/topic.

## Contributing

Feel free to fork the repository, open issues, or submit pull requests.

## License

This project is open-source and available under the [MIT License](LICENSE).
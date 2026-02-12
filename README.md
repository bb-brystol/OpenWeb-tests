# OpenWeb Bot Load Tester

A simple, asynchronous load-testing script for chat-based web applications (e.g. OpenWeb-style LLM interfaces).

**VERY IMPORTANT – FOR PERSONAL TESTING ONLY**  
This tool is strictly intended for testing **your own** local, development, or staging environments.  
Running it against any third-party website without explicit permission is illegal (Denial-of-Service attack).

## What does this script do?

1. Creates the specified number of test accounts (bots)
2. Registers and logs in each bot
3. Sends several randomly chosen creative prompts to the chat
4. Measures how long the AI takes to respond
5. Repeats the process for each bot
6. Prints detailed per-bot and overall statistics

## Main settings you can (and should) change

These are the most important variables at the top of the file:

```python
BASE_URL   = "http://localhost:3000"     # Your local/test server address
USERS      = 2                           # Number of simultaneous bots (start low!)
PASSWORD   = "your-test-password-here"   # Password used for ALL bot registrations
MAX_PROMPTS = 5                          # How many messages each bot sends
PROMPT_INTERVAL = (10, 20)               # Random delay between prompts [seconds]

#########################What exactly does each bot do?#########################
For each bot (numbered bot1, bot2, …):

Opens a headless Chromium browser
Goes to BASE_URL
Clicks the "Register" button
Fills the registration form:
Username: bot1, bot2, etc.
Email:    bot1@example.com, bot2@example.com, etc.
Password: the value from PASSWORD

Submits the registration
Waits for the chat input field to appear
Sends MAX_PROMPTS random prompts from the list
Measures time from sending prompt → new AI message appears
Waits a random time between 10–20 seconds (or your PROMPT_INTERVAL)
Closes the browser when finished

#########################Statistics printed at the end#########################
Per-bot summary (one line per bot):

BOT number
OK – number of successful responses
AVG(s) – average response time in seconds
TIMEOUTS – how many prompts timed out

Global stats:

Average answer time (across all successful responses)
P90 – 90th percentile response time
P95 – 95th percentile response time
Total test duration
Sent inquiries (USERS × MAX_PROMPTS)
Received answers
Total timeouts
Throughput (successful answers per second)

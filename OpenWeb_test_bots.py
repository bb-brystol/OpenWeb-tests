
"""
IMPORTANT LEGAL NOTICE / DISCLAIMER

This script is provided STRICTLY FOR EDUCATIONAL AND SCIENTIFIC PURPOSES ONLY.

It is intended exclusively for:
- personal testing
- research
- performance evaluation on systems YOU OWN or have EXPLICIT WRITTEN PERMISSION to test

Using this code against any website, server or service that you do NOT own 
and do NOT have explicit authorization to load-test constitutes an unauthorized 
Denial of Service (DoS) attack and is ILLEGAL in most jurisdictions.

The author assumes NO RESPONSIBILITY and NO LIABILITY for any misuse, 
damage, legal consequences or other harm resulting from the use of this script.

USE AT YOUR OWN RISK.
"""




import asyncio
from playwright.async_api import async_playwright
import random
import time
from statistics import mean
import numpy as np

#below change for your openweb server
BASE_URL = "http://localhost:3000"
#you can change how many bots you want
USERS = 5
PASSWORD = ""
PROMPT_INTERVAL = (10, 20)
MAX_PROMPTS = 5

REGISTER_BUTTON     = "text=Zarejestruj"
USERNAME_INPUT      = "input[type='text'], input[placeholder*='name' i]"
EMAIL_INPUT         = "input[type='email']"
PASSWORD_INPUT      = "input[type='password']"
SUBMIT_BUTTON       = "button[type='submit']"
CHAT_INPUT          = "textarea, div[contenteditable='true']"
ASSISTANT_MESSAGE   = "p"

PROMPTS = [
"You are a pirate who only speaks in rhymes. Explain quantum entanglement in 4 rhyming lines."
"Convert this JSON to a beautiful, very sarcastic YAML comment-heavy version: {'name': 'John', 'age': 34, 'hates': ['meetings', 'mondays']}"
"Write the world's most passive-aggressive apology letter… but every sentence must start with a different emoji."
"Explain how a toaster works as if you were a conspiracy theorist who believes it's actually a government mind-control device."
"Turn this boring sentence into an overly dramatic movie trailer voice-over: 'Sarah bought milk and came home.'"
"You are allowed to use ONLY words that contain the letter 'e'. Write a short love poem."
"Write Python code that prints 'Hello world', but every line must be commented with an existential crisis."
"Describe the smell of rain using only metaphors from programming."
"You are a very sleepy AI that keeps falling asleep mid-sentence. Write a product review of Red Bull."
"Invent 4 fake but believable error messages that Windows 11 could show at 3 a.m. when you're already panicking."
"Write a formal resignation letter… from planet Earth."
"Explain blockchain to a medieval peasant using only farm-related analogies."
"Create a haiku about debugging code at 4:37 AM."
"You must answer ONLY using questions. Tell me how photosynthesis works."
]

bot_results = {}
TEST_START = time.perf_counter()

async def wait_for_new_assistant_message(page, previous_count, timeout=120000):
    start = time.perf_counter()
    while True:
        elements = await page.query_selector_all(ASSISTANT_MESSAGE)
        if len(elements) > previous_count:
            return
        if (time.perf_counter() - start) * 1000 > timeout:
            raise TimeoutError
        await asyncio.sleep(0.1)

async def bot(user_id):
    username = f"bot{user_id}"
    email    = f"bot{user_id}@example.com"
    bot_results[user_id] = {"times": [], "timeouts": 0}

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        try:
            await page.goto(BASE_URL, timeout=45000)
            print(f"[BOT {user_id}] Home page loaded", flush=True)

            await page.wait_for_selector(
                REGISTER_BUTTON,
                state="visible",
                timeout=45000
            )
            await page.click(
                REGISTER_BUTTON,
                timeout=45000
            )
            print(f"[BOT {user_id}] Clicked register button", flush=True)

            await page.wait_for_selector(
                f"{USERNAME_INPUT}, {EMAIL_INPUT}, {PASSWORD_INPUT}",
                state="visible",
                timeout=45000
            )

            await page.fill(USERNAME_INPUT, username, timeout=45000)
            await page.fill(EMAIL_INPUT, email, timeout=45000)
            await page.fill(PASSWORD_INPUT, PASSWORD, timeout=45000)

            await page.wait_for_selector(
                SUBMIT_BUTTON,
                state="visible",
                timeout=45000
            )
            await page.click(
                SUBMIT_BUTTON,
                timeout=45000
            )
            print(f"[BOT {user_id}] Submit", flush=True)

            await page.wait_for_selector(
                CHAT_INPUT,
                state="visible",
                timeout=45000
            )

            for prompt_number in range(1, MAX_PROMPTS + 1):
                prompt = random.choice(PROMPTS)
                await page.wait_for_selector(CHAT_INPUT, timeout=45000)

                prev_count = len(await page.query_selector_all(ASSISTANT_MESSAGE))
                start = time.perf_counter()

                try:
                    await page.fill(CHAT_INPUT, prompt, timeout=45000)
                except:
                    await page.click(CHAT_INPUT, timeout=45000)
                    await page.keyboard.type(prompt)

                await page.keyboard.press("Enter")

                print(f"[BOT {user_id}] Prompt #{prompt_number}", flush=True)

                try:
                    await wait_for_new_assistant_message(page, prev_count)
                    response_time = round(time.perf_counter() - start, 2)
                    bot_results[user_id]["times"].append(response_time)
                    print(f"[BOT {user_id}] OK {response_time}s", flush=True)
                except:
                    bot_results[user_id]["timeouts"] += 1
                    print(f"[BOT {user_id}] TIMEOUT", flush=True)

                await asyncio.sleep(random.uniform(*PROMPT_INTERVAL))

        except Exception as e:
            print(f"[BOT {user_id}] ERROR: {e}", flush=True)

        finally:
            await browser.close()

def print_summary():
    TEST_END = time.perf_counter()
    duration = TEST_END - TEST_START
    all_times = []
    total_timeouts = 0
    total_answers = 0

    print("\n=== Bots Resume ===")
    print(f"{'BOT':<5} {'OK':<6} {'AVG(s)':<10} {'TIMEOUTS':<10}")
    print("-" * 45)
    for bot_id, r in bot_results.items():
        all_times.extend(r["times"])
        total_timeouts += r["timeouts"]
        total_answers += len(r["times"])
        avg = round(mean(r["times"]), 2) if r["times"] else 0
        print(f"{bot_id:<5} {len(r['times']):<6} {avg:<10} {r['timeouts']:<10}")

    print("\n=== Global Stats ===")
    if all_times:
        print(f"Average answer time: {round(np.mean(all_times),2)} s")
        print(f"P90 : {round(np.percentile(all_times,90),2)} s")
        print(f"P95 : {round(np.percentile(all_times,95),2)} s")
    else:
        print("No answer")

    print("\n=== Throughput ===")
    print(f"Duration: {round(duration,2)} s")
    print(f"Sent inquiries: {USERS * MAX_PROMPTS}")
    print(f"Received answers: {total_answers}")
    print(f"Timeouts: {total_timeouts}")
    print(f"Throughput: {round(total_answers / duration,3)} queries/s")

async def main():
    tasks = [bot(i) for i in range(1, USERS + 1)]
    await asyncio.gather(*tasks)
    print_summary()

if __name__ == "__main__":
    asyncio.run(main())
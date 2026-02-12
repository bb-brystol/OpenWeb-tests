"""
CLEANUP SCRIPT – Removes test bot accounts from OpenWeb

Important:
- This script logs in as an administrator and deletes users
- Intended STRICTLY for your own test / local environment!
- Use at your own risk

Note: Make sure to adjust selectors and endpoints to match your actual OpenWeb admin panel!
"""

import asyncio
from playwright.async_api import async_playwright
import getpass

# ────────────────────────────────────────────────
#   Configuration – change these to match your setup
# ────────────────────────────────────────────────

BASE_URL = "http://localhost:3000"

# Selectors – adjust them to your actual admin panel HTML!
LOGIN_BUTTON          = "text=Sign in"                      # or "text=Zaloguj się", "button:has-text('Login')"
USERNAME_INPUT        = "input[type='email'], input[name='email'], input[placeholder*='email' i]"
PASSWORD_INPUT        = "input[type='password']"
SUBMIT_LOGIN          = "button[type='submit'], button:has-text('Sign in'), button:has-text('Login')"

# Selectors for the users list / table
USERS_LIST_SELECTOR    = ".users-list, table.users, div.user-item, [data-testid='users-table']"
USER_ROW_SELECTOR      = "tr.user-row, .user-row, li.user, [data-user-id]"
USERNAME_CELL_SELECTOR = "td.username, .username, span.username, [data-field='username']"
DELETE_BUTTON_SELECTOR = "button.delete, .delete-user, [data-action='delete'], button:has(svg.delete-icon)"

# ────────────────────────────────────────────────

async def cleanup_bots():
    print("=== OpenWeb – Cleanup Test Bots ===")
    print("This script will delete ALL users whose username starts with 'bot'\n")

    admin_email = input("Admin email: ").strip()
    if not admin_email:
        print("Email cannot be empty.")
        return

    admin_password = getpass.getpass("Admin password: ")
    if not admin_password:
        print("Password cannot be empty.")
        return

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        try:
            # 1. Navigate to base URL
            print(f"→ Opening {BASE_URL}")
            await page.goto(BASE_URL, timeout=45000)

            # 2. Click login button if visible
            if await page.is_visible(LOGIN_BUTTON, timeout=10000):
                await page.click(LOGIN_BUTTON, timeout=20000)
                print("→ Clicked login button")

            # 3. Fill login form
            print("→ Filling login credentials...")
            await page.wait_for_selector(USERNAME_INPUT, timeout=20000)
            await page.fill(USERNAME_INPUT, admin_email)
            await page.fill(PASSWORD_INPUT, admin_password)
            await page.click(SUBMIT_LOGIN)

            # 4. Wait for admin panel to load (simple delay – improve if possible)
            print("→ Waiting for admin panel to load...")
            await page.wait_for_timeout(3000)

            # Optional: wait for a specific element that confirms you're in admin area
            # await page.wait_for_selector("text=Users list", timeout=30000)

            # 5. (If needed) Navigate to users list page
            # await page.click("text=Users", timeout=15000)

            # 6. Find all users starting with "bot"
            print("→ Searching for test accounts (usernames starting with 'bot')...")
            user_rows = await page.query_selector_all(USER_ROW_SELECTOR)

            deleted_count = 0

            for row in user_rows:
                username_elem = await row.query_selector(USERNAME_CELL_SELECTOR)
                if not username_elem:
                    continue

                username = await username_elem.inner_text()
                username = username.strip()

                if not username.lower().startswith("bot"):
                    continue

                print(f"→ Found: {username}")

                # Look for delete button within this row
                delete_btn = await row.query_selector(DELETE_BUTTON_SELECTOR)
                if not delete_btn:
                    print(f"  ! Delete button not found for {username}")
                    continue

                # Click delete
                await delete_btn.click()

                # Handle confirmation dialog if it appears
                try:
                    confirm_btn = await page.wait_for_selector(
                        "button:has-text('Yes'), button:has-text('Confirm'), button:has-text('Delete'), [data-testid='confirm-delete']",
                        timeout=8000
                    )
                    await confirm_btn.click()
                    print(f"  ✓ Deleted: {username}")
                    deleted_count += 1
                    await page.wait_for_timeout(800)  # small delay between deletions
                except:
                    print(f"  ! Confirmation failed or no dialog for {username}")

            print(f"\n=== FINISHED ===")
            print(f"Successfully deleted {deleted_count} test accounts starting with 'bot'")

        except Exception as e:
            print(f"Error during cleanup: {e}")

        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(cleanup_bots())
from playwright.sync_api import Page, expect, sync_playwright

def run_verification():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # List to store console errors
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

        try:
            # Navigate to the index page
            page.goto("http://localhost:8080/site/index.html")

            # Find the link to the first simulation and click it
            first_sim_link = page.get_by_role("link").first
            expect(first_sim_link).to_be_visible()
            first_sim_link.click()

            # Wait for the new page to load and the canvas to be ready
            page.wait_for_load_state("networkidle")
            canvas = page.locator("#sim-canvas")
            expect(canvas).to_be_visible()

            # Give the simulation a moment to render something
            page.wait_for_timeout(1000)

            # Take a screenshot
            screenshot_path = "jules-scratch/verification/verification.png"
            page.screenshot(path=screenshot_path)
            print(f"Screenshot saved to {screenshot_path}")

            # Check for console errors
            if console_errors:
                print("Console errors found:")
                for error in console_errors:
                    print(error)
                # Raise an exception to fail the test
                raise Exception("Console errors detected during page load.")
            else:
                print("No console errors detected.")

        except Exception as e:
            print(f"An error occurred during Playwright verification: {e}")
            raise
        finally:
            browser.close()

if __name__ == "__main__":
    run_verification()

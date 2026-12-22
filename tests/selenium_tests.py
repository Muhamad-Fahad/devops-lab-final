"""
Section D: Selenium Automated Testing Suite (4 Test Cases)
Application: Apex Sports Club - Member & Activity Portal
Course: DevOps for Cloud Computing (CSC418) - Terminal Examination Fall 2026
Student: Muhammad Fahad Saeed (SP23-BSE-115)

Test Cases:
  1. Verify homepage loads and displays expected title/header elements
  2. Check frontend-to-backend API & database health connectivity (/health)
  3. Validate player registration form submission and MongoDB persistence
  4. Validate search filter and refresh button navigation/behavior

Usage:
    python tests/selenium_tests.py [APP_URL] [--headless]
Example:
    python tests/selenium_tests.py http://localhost:8080
    python tests/selenium_tests.py http://localhost:30080 --headless
"""
import argparse
import os
import sys
import time

if sys.platform.startswith("win"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


def _find_cached_chromedriver():
    """Find an already-downloaded chromedriver binary to avoid slow network fetches."""
    import glob
    home = os.path.expanduser("~")
    patterns = [
        os.path.join(home, ".wdm", "drivers", "chromedriver", "**", "chromedriver.exe"),
        os.path.join(home, ".wdm", "drivers", "chromedriver", "**", "chromedriver"),
        os.path.join(home, ".cache", "selenium", "chromedriver", "**", "chromedriver.exe"),
        os.path.join(home, ".cache", "selenium", "chromedriver", "**", "chromedriver"),
    ]
    matches = []
    for pat in patterns:
        matches.extend(glob.glob(pat, recursive=True))
    return sorted(matches)[-1] if matches else None


def create_driver(headless=False):
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1280,900")

    cached = _find_cached_chromedriver()
    if cached:
        try:
            return webdriver.Chrome(service=Service(cached), options=chrome_options)
        except Exception:
            pass

    try:
        return webdriver.Chrome(options=chrome_options)
    except Exception:
        from webdriver_manager.chrome import ChromeDriverManager
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=chrome_options)


def run_test_suite(app_url="http://localhost:8080", headless=False):
    print("=" * 72)
    print(" CSC418 Lab Final — Selenium Automated Test Suite (SP23-BSE-115)")
    print(f" Target URL : {app_url}")
    print(f" Headless   : {headless}")
    print("=" * 72)

    driver = None
    passed = 0
    total = 4
    unique_email = f"selenium.{int(time.time())}@sports.org"
    test_player_name = "Selenium Test Player"

    try:
        driver = create_driver(headless=headless)
        wait = WebDriverWait(driver, 15)

        # ---------------------------------------------------------------------
        # Test Case 1: Verify homepage loads & expected DOM elements are visible
        # ---------------------------------------------------------------------
        print("\n[TEST 1/4] Verify homepage loads and displays key UI elements...")
        driver.get(app_url)
        title_el = wait.until(EC.visibility_of_element_located((By.ID, "pageTitle")))
        assert "Sports" in title_el.text or "Registration" in title_el.text
        assert driver.find_element(By.ID, "sportsForm").is_displayed()
        assert driver.find_element(By.ID, "playersList").is_displayed()
        print(f"           [PASS] Page Title: '{title_el.text}'")
        passed += 1

        # ---------------------------------------------------------------------
        # Test Case 2: Check frontend-to-backend API response & DB status
        # ---------------------------------------------------------------------
        print("\n[TEST 2/4] Check frontend-to-backend API health & DB connectivity...")
        wait.until(lambda d: "loading" not in d.find_element(By.ID, "hostLabel").text.lower())
        host_text = driver.find_element(By.ID, "hostLabel").text
        db_status = driver.find_element(By.ID, "dbStatus").text
        assert host_text.startswith("Host:"), f"Unexpected host label: {host_text}"
        assert db_status == "Online", f"Expected DB Online, got: {db_status}"
        print(f"           [PASS] {host_text} | Database Status: {db_status}")
        passed += 1

        # ---------------------------------------------------------------------
        # Test Case 3: Validate player registration form & DB persistence
        # ---------------------------------------------------------------------
        print("\n[TEST 3/4] Validate registration form submission & DB persistence...")
        driver.find_element(By.ID, "playerName").send_keys(test_player_name)
        driver.find_element(By.ID, "playerEmail").send_keys(unique_email)
        Select(driver.find_element(By.ID, "sportCategory")).select_by_value("Football")
        Select(driver.find_element(By.ID, "skillLevel")).select_by_value("Advanced")
        driver.find_element(By.ID, "additionalNotes").send_keys("Automated Selenium test")
        driver.find_element(By.ID, "submitBtn").click()

        success_msg = wait.until(
            EC.visibility_of_element_located((By.ID, "submissionSuccessMsg"))
        )
        assert test_player_name in success_msg.text
        time.sleep(1.0)
        list_text = driver.find_element(By.ID, "playersList").text
        assert test_player_name in list_text, "Registered player not visible in directory"
        print(f"           [PASS] Success banner: '{success_msg.text}'")
        passed += 1

        # ---------------------------------------------------------------------
        # Test Case 4: Validate search filter & refresh button behavior
        # ---------------------------------------------------------------------
        print("\n[TEST 4/4] Validate search filter and Refresh button behavior...")
        search_box = driver.find_element(By.ID, "searchFilter")
        search_box.clear()
        search_box.send_keys(unique_email)
        time.sleep(0.5)
        filtered_count = driver.find_element(By.ID, "memberCount").text
        assert filtered_count == "1", f"Expected 1 filtered match, got {filtered_count}"

        search_box.clear()
        driver.find_element(By.CSS_SELECTOR, ".btn-refresh").click()
        time.sleep(1.0)
        total_count = int(driver.find_element(By.ID, "memberCount").text)
        assert total_count >= 1, "Refresh did not restore player list"
        print(f"           [PASS] Filter matched {filtered_count} player; Refresh loaded {total_count} players.")
        passed += 1

        # Capture proof screenshot
        os.makedirs("Screenshots", exist_ok=True)
        screenshot_path = os.path.join("Screenshots", "selenium_test_run.png")
        driver.save_screenshot(screenshot_path)
        print(f"\n[SCREENSHOT] Saved execution proof to: {screenshot_path}")

        print("\n" + "=" * 72)
        print(f" RESULT: {passed}/{total} TEST CASES PASSED")
        print("=" * 72)
        return True

    except Exception as exc:
        print(f"\n[FAIL] Test execution error ({passed}/{total} passed): {exc}")
        if driver:
            os.makedirs("Screenshots", exist_ok=True)
            err_path = os.path.join("Screenshots", "selenium_test_error.png")
            driver.save_screenshot(err_path)
            print(f"[SCREENSHOT] Failure screenshot saved to: {err_path}")
        return False
    finally:
        if driver:
            driver.quit()
            print("WebDriver closed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Apex Sports Club Selenium Test Suite")
    parser.add_argument("url", nargs="?", default="http://localhost:8080", help="Target app URL")
    parser.add_argument("--headless", action="store_true", help="Run Chrome in headless mode")
    args = parser.parse_args()

    ok = run_test_suite(app_url=args.url, headless=args.headless)
    sys.exit(0 if ok else 1)

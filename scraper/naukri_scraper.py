# =========================================================
# scraper/naukri_scraper.py
# =========================================================

import os
import time
import random
import logging
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.common.by import By

from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

from webdriver_manager.chrome import ChromeDriverManager

# =========================================================
# CONFIGURATION
# =========================================================

MAX_RETRIES = 3
MAX_CONSECUTIVE_BLOCKED_PAGES = 3

def ensure_valid_page(driver):

    title = (driver.title or "").strip().lower()
    html = (driver.page_source or "").strip().lower()

    if (
        "access denied" in title
        or "access denied" in html
        or len(html) < 1000
    ):
        raise RuntimeError(
            "Naukri returned a blocked or incomplete page "
            f"(title={driver.title!r}, "
            f"html_length={len(html)})"
        )

# =========================================================
# CREATE CHROME DRIVER
# =========================================================

def create_driver():

    options = Options()

    # Headless Chrome for CI / GitHub Actions
    is_ci = os.getenv("CI", "").lower() == "true"

    if is_ci:
        options.add_argument("--headless=new")
        logging.info("Chrome CI headless mode enabled")

    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    options.add_argument(
        "--disable-blink-features=AutomationControlled"
    )

    options.add_argument("--log-level=3")

    options.add_experimental_option(

        "excludeSwitches",

        ["enable-automation"]

    )

    options.add_experimental_option(

        "useAutomationExtension",

        False

    )

    driver = webdriver.Chrome(

        service=Service(

            ChromeDriverManager().install()

        ),

        options=options

    )

    driver.set_page_load_timeout(60)

    driver.maximize_window()

    return driver

# =========================================================
# PAGE SCROLL
# =========================================================

def scroll_page(driver):

    driver.execute_script(
        "window.scrollTo(0, document.body.scrollHeight);"
    )

    time.sleep(1)

    driver.execute_script(
        "window.scrollTo(0, 0);"
    )

    time.sleep(0.5)
# =========================================================
# SCRAPE NAUKRI JOBS
# =========================================================

def scrape_naukri_jobs(keyword, pages=10):

    jobs = []

    seen_links = set()
    consecutive_blocked_pages = 0

    driver = None

    try:

        logging.info("=" * 60)
        logging.info(f"Keyword : {keyword}")
        logging.info("=" * 60)

        driver = create_driver()

        wait = WebDriverWait(driver, 20)

        # =================================================
        # LOOP PAGES
        # =================================================

        for page in range(1, pages + 1):

            success = False
            cards = []

            # =============================================
            # RETRY FAILED PAGE
            # =============================================

            for attempt in range(MAX_RETRIES):

                try:
                    if page == 1:
                        url = f"https://www.naukri.com/{keyword}-jobs"
                    else:
                        url = f"https://www.naukri.com/{keyword}-jobs-{page}"

                    logging.info(
                        f"Opening Page {page} "
                        f"(attempt {attempt + 1}/{MAX_RETRIES})"
                    )

                    driver.get(url)
                    time.sleep(3)

                    ensure_valid_page(driver)
                    scroll_page(driver)

                    if os.getenv("CI", "").lower() == "true":
                        logging.info(f"CI PAGE URL: {driver.current_url}")
                        logging.info(f"CI PAGE TITLE: {driver.title}")
                        logging.info(
                            f"CI HTML LENGTH: {len(driver.page_source)}"
                        )
                        logging.info(
                            "CI srp-jobtuple-wrapper COUNT: "
                            f"{len(driver.find_elements(By.CSS_SELECTOR, 'div.srp-jobtuple-wrapper'))}"
                        )
                        logging.info(
                            "CI jobTuple COUNT: "
                            f"{len(driver.find_elements(By.CSS_SELECTOR, 'div.jobTuple'))}"
                        )
                        logging.info(
                            "CI article COUNT: "
                            f"{len(driver.find_elements(By.CSS_SELECTOR, 'article'))}"
                        )
                        logging.info(
                            "CI TITLE LINK COUNT: "
                            f"{len(driver.find_elements(By.CSS_SELECTOR, 'a.title'))}"
                        )

                    selector = (
                        "div.srp-jobtuple-wrapper > div.cust-job-tuple"
                    )

                    wait.until(
                        EC.presence_of_element_located(
                            (By.CSS_SELECTOR, selector)
                        )
                    )

                    cards = driver.find_elements(
                        By.CSS_SELECTOR,
                        selector
                    )

                    if not cards:
                        logging.warning(
                            f"No job cards found on page {page}"
                        )
                        if attempt < MAX_RETRIES - 1:
                            time.sleep(2 * (attempt + 1))
                        continue

                    logging.info(
                        f"Page {page}: {len(cards)} jobs"
                    )

                    consecutive_blocked_pages = 0
                    success = True
                    break

                except RuntimeError as e:
                    consecutive_blocked_pages += 1

                    logging.warning(
                        f"Page {page} blocked or incomplete: {e}"
                    )
                    logging.warning(
                        "Consecutive blocked pages: "
                        f"{consecutive_blocked_pages}/"
                        f"{MAX_CONSECUTIVE_BLOCKED_PAGES}"
                    )

                    if (
                        consecutive_blocked_pages
                        >= MAX_CONSECUTIVE_BLOCKED_PAGES
                    ):
                        logging.warning(
                            "Repeated blocked pages detected. "
                            "Stopping pagination for this keyword."
                        )
                        break

                except TimeoutException as e:
                    logging.warning(
                        f"Timeout loading page {page}, "
                        f"attempt {attempt + 1}/{MAX_RETRIES}: {e}"
                    )

                except WebDriverException as e:
                    logging.warning(
                        f"Browser error on page {page}, "
                        f"attempt {attempt + 1}/{MAX_RETRIES}: {e}"
                    )

                if attempt < MAX_RETRIES - 1:
                    time.sleep(2 * (attempt + 1))

            # =============================================
            # VALIDATE PAGE BEFORE PROCESSING CARDS
            # =============================================

            if (
                consecutive_blocked_pages
                >= MAX_CONSECUTIVE_BLOCKED_PAGES
            ):
                break

            if not success:
                logging.warning(
                    f"Skipping page {page}: "
                    "no successful page load after retries."
                )
                continue

            # =============================================
            # LOOP JOB CARDS
            # =============================================

            for card in cards:
                # ==========================================
                # TITLE
                # ==========================================

                try:

                    title = card.find_element(

                        By.CSS_SELECTOR,

                        "a.title"

                    ).text.strip()

                except:

                    title = "Unknown"

                # ==========================================
                # COMPANY
                # ==========================================

                try:

                    company = card.find_element(

                        By.CSS_SELECTOR,

                        "a.comp-name"

                    ).text.strip()

                except:

                    company = "Unknown"

                # ==========================================
                # LOCATION
                # ==========================================

                try:

                    location = card.find_element(

                        By.CSS_SELECTOR,

                        "span.locWdth"

                    ).text.strip()

                except:

                    location = "Unknown"

                # ==========================================
                # EXPERIENCE
                # ==========================================

                try:

                    experience = card.find_element(

                        By.CSS_SELECTOR,

                        "span.expwdth"

                    ).text.strip()

                except:

                    experience = "Not Available"

                # ==========================================
                # SALARY
                # ==========================================

                try:

                    salary = card.find_element(

                        By.CSS_SELECTOR,

                        "span.sal"

                    ).text.strip()

                except:

                    salary = "Not Available"

                # ==========================================
                # SKILLS
                # ==========================================

                skills = []

                try:

                    skill_elements = card.find_elements(

                        By.CSS_SELECTOR,

                        "ul.tags-gt li"

                    )

                    for skill in skill_elements:

                        text = skill.text.strip()

                        if text:

                            skills.append(text)

                except:

                    pass

                # ==========================================
                # JOB LINK
                # ==========================================

                try:

                    job_link = card.find_element(

                        By.CSS_SELECTOR,

                        "a.title"

                    ).get_attribute("href")

                except:

                    job_link = ""

                # ==========================================
                # REMOVE DUPLICATES
                # ==========================================

                if not job_link:

                    logging.warning(
                        "Skipping job with missing Job_Link"
                    )

                    continue

                if job_link in seen_links:

                    continue

                seen_links.add(job_link)

                # ==========================================
                # POSTED DATE
                # ==========================================
                try:
                    posted_date = card.find_element(
                        By.CSS_SELECTOR,
                        "span.job-post-day"
                    ).text.strip()

                    if not posted_date:
                        posted_date = "Not Available"

                except Exception:
                    posted_date = "Not Available"

                # ==========================================
                # KEYWORD
                # ==========================================

                keyword_name = keyword.replace(

                    "-",

                    " "

                ).title()

                # ==========================================
                # SAVE JOB
                # ==========================================

                jobs.append({

                    "Title": title,

                    "Company": company,

                    "Location": location,

                    "Experience": experience,

                    "Salary": salary,

                    "Skills": skills,

                    "Keyword": keyword_name,

                    "Source": "Naukri",

                    "Posted_Date": posted_date,

                    "Scraped_At": datetime.now().astimezone().isoformat(timespec="seconds"),

                    "Job_Link": job_link

                })

            logging.info(

                f"Collected {len(jobs)} jobs so far."

            )
                    # =================================================
        # END PAGE LOOP
        # =================================================

        logging.info("")
        logging.info("=" * 60)
        logging.info(
            f"{keyword} Completed"
        )
        logging.info(
            f"Total Jobs : {len(jobs)}"
        )
        logging.info("=" * 60)

    except Exception as e:

        logging.error(
            f"Fatal Error ({keyword}) : {e}"
        )

    finally:

        # =============================================
        # CLOSE BROWSER
        # =============================================

        if driver:

            try:

                driver.quit()

                logging.info(
                    "Chrome Driver Closed"
                )

            except Exception:

                pass

      # =====================================================
    # FINAL SCRAPER SUMMARY
    # =====================================================

    logging.info("")
    logging.info("=" * 60)
    logging.info(
        f"Keyword          : {keyword}"
    )
    logging.info(
        f"Jobs Collected   : {len(jobs)}"
    )
    logging.info(
        f"Unique Job Links : {len(seen_links)}"
    )
    logging.info("=" * 60)

    return jobs

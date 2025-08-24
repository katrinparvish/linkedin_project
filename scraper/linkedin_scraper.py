from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from time import sleep

class LinkedInScraper:
    def __init__(self):
        self.driver = None

    def setup_driver(self):
        options = Options()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")

        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    def scrape_jobs(self, job_title, location="", max_jobs=10):
        try:
            self.setup_driver()
            url = f"https://www.linkedin.com/jobs/search?keywords={job_title.replace(' ', '%20')}"
            if location:
                url += f"&location={location.replace(' ', '%20')}"
            url += "&f_TPR=r86400"

            self.driver.get(url)
            sleep(4)

            jobs = []
            job_cards = self.driver.find_elements(By.XPATH,"//div[contains(@class, 'job') or contains(@class, 'card')]//a[contains(@href, '/jobs/view/')]")

            for i, job_card in enumerate(job_cards[:max_jobs]):
                try:
                    link = job_card.get_attribute('href')
                    title = (job_card.get_attribute('aria-label') or job_card.text or job_card.get_attribute('title') or "unknown title")
                    parent = job_card.find_element(By.XPATH, "./ancestor::div[contains(@class, 'job') or contains(@class, 'card')][1]")

                    try:
                        company = parent.find_element(By.XPATH, ".//h4 | .//span[contains(text(), 'Inc') or contains(text(), 'Corp') or contains(text(), 'Ltd') or contains(text(), 'Co')]").text
                    except:
                        company = "unknown company "

                    try:
                         location_elem = parent.find_element(By.XPATH, ".//span[contains(text(), ',') or contains(text(), 'Remote') or contains(@class, 'location')]"  )
                         location_text = location_elem.text
                    except:
                         location_text = "unknown location"

                    if title and link:
                        jobs.append({
                            'title': title.strip(),
                            'company': company.strip(),
                            'location': location_text.strip(),
                            'link': link,
                        })
                except:
                    continue

            if not jobs:
                simple_links = self.driver.find_elements(By.XPATH, "//a[contains(@href, '/jobs/view/')]")
                for i, link in enumerate(simple_links[:max_jobs]):
                    try:
                        href = link.get_attribute('href')
                        title = link.text or link.get_attribute('aria-label') or f"job {i+1}"
                        if href and title:
                            jobs.append({
                                'title': title.strip(),
                                'company': 'N/A',
                                'location': 'N/A',
                                'link': href,
                            })
                    except:
                        continue

            return jobs
        except:
            return []
        finally:
            if self.driver:
                self.driver.quit()
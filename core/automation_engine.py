from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
# Removed explicit webdriver_manager to rely on Selenium 4.x native manager
import time

class AutomationEngine:
    def __init__(self):
        self.driver = None
        self._init_driver()

    def _init_driver(self):
        """Initializes the Chrome Driver."""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
        
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_experimental_option("detach", True) # Keep browser open
        options.add_argument("--disable-infobars")
        # Suppress logging
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        
        try:
            print("  - Setting up Chrome (Selenium Manager)...")
            self.driver = webdriver.Chrome(options=options)
            print("  - Chrome Driver initialized.")
        except Exception as e:
            print(f"  - Failed to init Selenium: {e}")
            print("  - PLEASE NOTE: You must have Google Chrome installed on this computer.")
            self.driver = None

    def _is_driver_alive(self):
        """Checks if the driver is responsive."""
        if not self.driver: 
            return False
        try:
            # Check if we can get the title (cheap check)
            _ = self.driver.title
            return True
        except:
            return False

    def ensure_browser_open(self):
        """Restarts browser if it was closed."""
        if not self._is_driver_alive():
            print("  - Browser connection lost. Restarting...")
            self._init_driver()
            return True # Restarted
        return False # Was already open

    def open_website(self, url):
        self.ensure_browser_open()
        if not self.driver: return "Could not launch browser."
        
        try:
            if not url.startswith('http'):
                url = 'https://' + url
            self.driver.get(url)
            return f"Opened {url}"
        except Exception as e:
            return f"Error opening website: {e}"

    def google_search(self, query):
        self.ensure_browser_open()
        if not self.driver: return "Could not launch browser."
        try:
            self.driver.get("https://www.google.com")
            search_box = self.driver.find_element(By.NAME, "q")
            search_box.clear()
            search_box.send_keys(query)
            search_box.send_keys(Keys.RETURN)
            return f"Searched for {query}"
        except Exception as e:
            return f"Error searching Google: {e}"

    def play_youtube(self, query):
        self.ensure_browser_open()
        if not self.driver: return "Could not launch browser."
        try:
            # Direct search URL to skip home page load
            url = f"https://www.youtube.com/results?search_query={query}"
            self.driver.get(url)
            time.sleep(2) # Wait for results
            
            # Click the first video title (ytd-video-renderer)
            # This selector finds the main video title link
            video = self.driver.find_element(By.CSS_SELECTOR, "a#video-title")
            title = video.get_attribute("title")
            video.click()
            return f"Playing {title} on YouTube."
        except Exception as e:
            print(f"YouTube Error: {e}")
            return f"Could not play video: {e}"

    def get_browser_state(self):
        # Don't force open just for checking state, but check liveness
        if not self._is_driver_alive(): return "Browser closed/not running."
        try:
            # Get Title, URL, and a snippet of the Body text
            title = self.driver.title
            url = self.driver.current_url
            try:
                # Grab first 500 characters of visible text to give context
                body_text = self.driver.find_element(By.TAG_NAME, "body").text[:500].replace('\n', ' ')
            except:
                body_text = "No content visible"
            
            return f"Title: {title}\nURL: {url}\nContent Snippet: {body_text}..."
        except:
            return "Browser active but state unknown."

    def click_element(self, text):
        self.ensure_browser_open()
        if not self.driver: return "Browser failure."
        try:
            # Case-insensitive XPath using translate
            # Translates all uppercase to lowercase for comparison
            # Note: This is a bit verbose in XPath 1.0 but works
            
            # Simple direct match first (fastest)
            xpath_direct = f"//*[translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz') = '{text.lower()}']"
            
            # Contains match (broader)
            xpath_contains = f"//*[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{text.lower()}')]"
            
            # Attribute match (href, title, aria-label)
            xpath_attr = f"//*[@title='{text}'] | //a[contains(@href, '{text}')] | //*[@aria-label='{text}']"

            # Combine them (Prioritize exact match)
            for xpath in [xpath_direct, xpath_attr, xpath_contains]:
                elements = self.driver.find_elements(By.XPATH, xpath)
                visible = [e for e in elements if e.is_displayed()]
                if visible:
                    target = visible[0]
                    # Try Selenium Click
                    try:
                        target.click()
                    except:
                        # Fallback to JS Click (for obscured elements)
                        self.driver.execute_script("arguments[0].click();", target)
                    return f"Clicked on '{text}'"
            
            return f"Could not find executable element with text '{text}'"
        except Exception as e:
            return f"Error clicking: {e}"

    def press_key(self, key_name):
        self.ensure_browser_open()
        if not self.driver: return "Browser failure."
        try:
            action = webdriver.ActionChains(self.driver)
            if key_name.lower() == "space" or key_name.lower() == "play" or key_name.lower() == "pause":
                action.send_keys(Keys.SPACE).perform()
                return "Pressed Space (Play/Pause)"
            elif key_name.lower() == "enter":
                action.send_keys(Keys.ENTER).perform()
                return "Pressed Enter"
            elif key_name.lower() == "escape":
                action.send_keys(Keys.ESCAPE).perform()
                return "Pressed Escape"
            else:
                return f"Key '{key_name}' not mapped."
        except Exception as e:
            return f"Error pressing key: {e}"

    def browser_nav(self, action):
        self.ensure_browser_open()
        if not self.driver: return "Browser failure."
        try:
            if action == "refresh":
                self.driver.refresh()
                return "Refreshed page."
            elif action == "back":
                self.driver.back()
                return "Went back."
            elif action == "forward":
                self.driver.forward()
                return "Went forward."
            elif action == "scroll_up":
                self.driver.execute_script("window.scrollBy(0, -600);")
                return "Scrolled up."
            elif action == "scroll_down":
                self.driver.execute_script("window.scrollBy(0, 600);")
                return "Scrolled down."
            elif action == "scroll_top":
                self.driver.execute_script("window.scrollTo(0, 0);")
                return "Scrolled to top."
            elif action == "scroll_bottom":
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                return "Scrolled to bottom."
            else:
                return "Unknown navigation action."
        except Exception as e:
            return f"Navigation error: {e}"

    def quit(self):
        if self.driver:
            self.driver.quit()

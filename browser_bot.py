import time
import threading
import random
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC



RANDOM_COMMENTS = [
    "Great job! 👏", "Amazing work! 🌟", "Well done! ✅", "Fantastic effort! 🎉", 
    "Outstanding performance! 🏆", "Excellent job! 🎯", "Keep it up! 💪", "Brilliant work! ✨", 
    "Superb job! 👌", "Impressive work! 😍", "You nailed it! 🔥", "Awesome result! 😎", 
    "Beautifully done! 🌸", "Top performance! 🥇", "Remarkable job! ⭐", "Truly inspiring! 💡", 
    "Great achievement! 🎖️", "Wonderful effort! 🌈", "Exceptional work! 💎", "Bravo! 👏", 
    "You did great! 👍", "Simply amazing! 🤩", "Perfectly done! ✔️", "Keep going! 🚀", 
    "Great progress! 📈", "Fantastic job! 🎊", "You’re doing great! 😊", "Spectacular work! 🌟", 
    "Very impressive! 👏", "Absolutely fantastic! 😃", "Nicely done! 👌", "Incredible work! 🔥", 
    "Great skills! 🧠", "You rock! 🎸", "Such talent! 🎨", "Way to go! 🥳", "Keep pushing! 💥", 
    "Excellent effort! 💯", "Super job! 🌟", "Magnificent work! 👑", "Great energy! ⚡", 
    "So creative! 🎬", "Outstanding job! 🏆", "Pure excellence! 💎", "Very well done! 👍", 
    "Impressive job! 👏", "You’re amazing! 🌟", "Great dedication! 💪", "Phenomenal work! 🎉", 
    "Love your work! ❤️", "Strong performance! 💥", "You did awesome! 😎", "Great improvement! 📊", 
    "Wonderful job! 🌸", "Keep up the good work! 👍", "Truly great! 🌟", "Brilliant effort! ✨", 
    "You’re a star! ⭐", "Fantastic performance! 🎭", "So impressive! 😍", "Marvelous job! 🎊", 
    "Exceptional performance! 💎", "Keep thriving! 🌱", "You did it! 🎉", "Excellent performance! 🏅", 
    "Great consistency! 🔁", "So well done! 👏", "Awesome effort! 🔥", "Keep growing! 🌿", 
    "Absolutely amazing! 🤩", "Outstanding effort! 🏆", "Great focus! 🎯", "Keep winning! 🥇", 
    "You’re the best! 👑", "Incredible effort! 💥", "Terrific job! 👏", "Great attitude! 😊", 
    "Keep inspiring! 💡", "Excellent results! 📈", "Very creative! 🎨", "You shine! ✨", 
    "Top achievement! 🏆", "Remarkable performance! 🌟", "Great passion! ❤️", "Simply brilliant! 💡", 
    "You’re unstoppable! 🚀", "Fantastic creativity! 🎬", "Keep excelling! 🏅", "Great commitment! 💪", 
    "Outstanding results! 📊", "Super impressive! 👏", "Keep achieving! 🎯", "A job well done! 👍", 
    "You’re fantastic! 🌟", "Great teamwork! 🤝", "Absolutely amazing work! 🎉", "Proud of you! 🥹"
]

class BrowserBot:
    def __init__(self, email, password, profile_path):
        self.email = email
        self.password = password
        self.profile_path = profile_path
        self.driver = None
        self.running = False
        self.thread = None

    def start_browser(self, mobile_mode=True, **kwargs):
        # If driver is already running, don't start a new one
        if self.driver:
            try:
                # Check if alive
                self.driver.current_url
                print(f"[{self.email}] Browser already open.")
                return
            except:
                self.driver = None # Was closed manually or crashed

        options = Options()
        options.add_argument(f"user-data-dir={self.profile_path}")
        # options.add_argument("--headless") # User wants to see it
        
        if mobile_mode:
            # options.add_experimental_option("mobileEmulation", mobile_emulation)
            
            # User requested configuration: Random UA from file
            ua_list = [
                'Mozilla/5.0 (iPhone; CPU iPhone OS 13_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/145.0.0.0 Mobile/15E148 Safari/604.1'
            ]
            try:
                if os.path.exists("UserAgent.txt"):
                    with open("UserAgent.txt", "r") as f:
                        lines = [l.strip() for l in f.readlines() if l.strip() and not l.startswith("\\")]
                        if lines: ua_list = lines
            except:
                pass
            
            selected_ua = random.choice(ua_list)
            self.current_ua = selected_ua # Store for UI update
            
            options.add_argument(f'--user-agent={selected_ua}')
            options.add_argument('--app=https://m.youtube.com')
            w_size = kwargs.get("window_size", (350, 430))
            options.add_argument(f'window-size={w_size[0]},{w_size[1]}')
            
            if "window_position" in kwargs and kwargs["window_position"]:
                x, y = kwargs["window_position"]
                options.add_argument(f'--window-position={x},{y}')

        # Anti-Detection / Security Bypass
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        # Standard clean setup
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--remote-debugging-port=0") 
        
        # Restore session / profile
        options.add_argument(f"user-data-dir={self.profile_path}")

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        
        # Execute CDP command to mask webdriver
        self.driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": """
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                })
            """
        })
        
        self.running = True

    def login_google(self):
        if not self.driver: return
        
        try:
            print(f"[{self.email}] Navigating to Google Login...")
            self.driver.get("https://accounts.google.com/signin")
            time.sleep(5)  # SLOW DOWN
            
            # 1. Check if already logged in
            if "myaccount.google.com" in self.driver.current_url or "https://www.google.com" in self.driver.current_url:
                print(f"[{self.email}] Already logged in.")
                return

            # 2. Enter Email
            try:
                print(f"[{self.email}] Entering email...")
                email_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//input[@type='email' or @name='identifier']"))
                )
                time.sleep(2) # SLOW DOWN
                email_input.clear()
                email_input.send_keys(self.email)
                time.sleep(2) # SLOW DOWN before click
                
                # Click Next
                next_btn = self.driver.find_element(By.ID, "identifierNext")
                next_btn.click()
                time.sleep(5) # SLOW DOWN after email
            except Exception as e:
                # Critical failure
                print(f"[{self.email}] Email step failed: {e}. Closing session.")
                self.close()
                return

            # 3. Enter Password
            try:
                print(f"[{self.email}] Waiting for password field...")
                pwd_input = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//input[@type='password' or @name='Passwd']"))
                )
                time.sleep(5) # SLOW DOWN before typing password
                pwd_input.clear()
                pwd_input.send_keys(self.password)
                time.sleep(2) # SLOW DOWN before click
                
                # Click Next
                pwd_next = self.driver.find_element(By.ID, "passwordNext")
                pwd_next.click()
                print(f"[{self.email}] Password submitted.")
            except Exception as e:
                 print(f"[{self.email}] Password step failed: {e}. Closing session.")
                 self.close()
                 return

            # 4. Wait for redirection or 2FA
            print(f"[{self.email}] Waiting for login completion...")
            
            # Check for 2FA / Challenge loop
            max_wait = 300 # Wait up to 5 minutes for user intervention
            start_wait = time.time()
            
            while True:
                current_url = self.driver.current_url
                
                # Check for explicit Success URLs
                is_success = False
                if "myaccount.google.com" in current_url: is_success = True
                elif "youtube.com" in current_url: is_success = True
                elif "https://www.google.com" in current_url: is_success = True
                elif "accounts.google.com/ManageAccount" in current_url: is_success = True
                
                # Also consider success if we are NOT on a signin/challenge page anymore 
                # (and have moved past the initial login URL)
                if "challenge" not in current_url and "signin" not in current_url and "accounts.google.com" in current_url:
                     # This might be risky if it's just loading, but usually means we passed the gate
                     pass

                if is_success:
                    if "challenge" not in current_url and "signin" not in current_url:
                        print(f"[{self.email}] Login Successful!")
                        break
                
                # Check for 2FA/Challenge URL indicators
                if "challenge" in current_url or "signin/v2/challenge" in current_url:
                    print(f"[{self.email}] 2FA/Challenge DETECTED! Please approve manually on your device...")
                
                if time.time() - start_wait > max_wait:
                    print(f"[{self.email}] Login timed out waiting for user intervention.")
                    break
                    
                time.sleep(1) # Faster polling (1s) to break the moment user approves
            
            # Optional: Navigate to YouTube to confirm
            self.driver.get("https://m.youtube.com")
            
        except Exception as e:
            print(f"[{self.email}] Login General Error: {e}. Closing session.")
            # Don't close immediately if it was just a timeout, maybe user is slow
            # self.close() 
            return

    def go_to_video(self, url, ractive_mode=False, duration=None, interaction_opts=None, scroll_interval=1):
        if not self.driver: return
        if not url:
            print(f"[{self.email}] No URL provided for view task.")
            return
        try:
            self.driver.get(url)
            print(f"[{self.email}] Watching: {url}")
            
            # Wait for video to load
            time.sleep(5)
            
            if interaction_opts:
                self.perform_interactions(interaction_opts)
            
            if ractive_mode:
                self.start_ractive_scroll(scroll_interval)
            
            if duration:
                print(f"[{self.email}] Viewing for {duration} seconds...")
                time.sleep(duration)
                print(f"[{self.email}] View complete. Closing.")
                self.close()
                
        except Exception as e:
            print(f"[{self.email}] Error going to video: {e}")

    def perform_interactions(self, options):
        if not self.driver: return
        
        # Like
        if options.get("like"):
            self._perform_like_action()

        # Subscribe
        if options.get("subscribe"):
            self._perform_subscribe_action()
                
        # Comment need login
        if options.get("comment") or options.get("random_comment"):
            try:
                # Determine Qty
                qty = 1
                try: 
                    # Assuming full_options passed "max_comments" as string or int
                    qty = int(options.get("max_comments", 1))
                except: 
                    qty = 1
                
                if qty < 1: qty = 1
                
                # Check URL for Short vs Long once or per comment? 
                # Doing it per comment allows for flexibility if we somehow navigate.
                
                for i in range(qty):
                    if not self.running: break
                    
                    comment_text = ""
                    if options.get("random_comment"):
                        comment_text = random.choice(RANDOM_COMMENTS)
                    else:
                        comment_text = options.get("comment_text", "")
                    
                    if comment_text:
                        self.post_comment(comment_text)
                        
                        if i < qty - 1:
                            time.sleep(random.uniform(2, 5))
            except Exception as e:
                print(f"[{self.email}] Comment interaction failed: {e}")

    def _perform_like_action(self):
        try:
                # Try multiple selectors for mobile like button (Long video & Shorts)
                selectors = [
                    "//button[contains(@aria-label, 'like this video')]",
                    "//ytm-toggle-button-renderer[contains(@class, 'like-button')]",
                    "//div[contains(@class, 'slim-video-action-bar-actions')]//button",
                    "//ytm-like-button-renderer//button",
                    "//div[@id='like-button']//button",
                    "//button[contains(@aria-label, 'Like') and not(contains(@aria-label, 'Dislike'))]"
                ]
                
                button = None
                for xpath in selectors:
                    try:
                        button = self.driver.find_element(By.XPATH, xpath)
                        if button: break
                    except:
                        continue
                
                if button:
                    button.click()
                    print(f"[{self.email}] Liked video.")
                    time.sleep(2) 
                else:
                    print(f"[{self.email}] Like button not found.")
        except Exception as e:
                print(f"[{self.email}] Failed to like: {e}")

    def _perform_subscribe_action(self):
            try:
                # Subscribe button selectors (Safe: avoid Unsubscribe)
                selectors = [
                    "//button[contains(@aria-label, 'Subscribe') and not(contains(@aria-label, 'Unsubscribe'))]",
                    "//ytm-subscribe-button-renderer//button[not(contains(@aria-label, 'Unsubscribe'))]",
                    "//div[contains(@class, 'subscribe-button')]//button",
                    "//button[.//span[contains(text(), 'Subscribe') and not(contains(text(), 'Unsubscribe'))]]",
                    "//button[contains(@class, 'yt-spec-button-shape-next') and .//span[contains(text(), 'Subscribe')]]"
                ]
                
                button = None
                for xpath in selectors:
                    try:
                        button = self.driver.find_element(By.XPATH, xpath)
                        if button: break
                    except:
                        continue
                        
                if button:
                    button.click()
                    print(f"[{self.email}] Subscribed.")
                else:
                    print(f"[{self.email}] Subscribe button not found.")
            except Exception as e:
                print(f"[{self.email}] Failed to subscribe: {e}")

    def post_comment(self, text):
        if not self.driver: return
        
        # Detect Short vs Long
        try:
            current_url = self.driver.current_url
            if "/shorts/" in current_url:
                self.post_comment_short(text)
            else:
                self.post_comment_long(text)
        except Exception as e:
            print(f"[{self.email}] Error dispatching comment: {e}")

    def post_comment_short(self, text):
        print(f"[{self.email}] Posting comment (Shorts method): {text}")
        try:
            # 1. Open Comment Section
            # User Short Open: //*[@id="button-bar"]/reel-action-bar-view-model/button-view-model[1]/label/button/yt-touch-feedback-shape/div[2]
            found_section = False
            open_selectors = [
                "//*[@id='button-bar']/reel-action-bar-view-model/button-view-model[1]/label/button/yt-touch-feedback-shape/div[2]",
                "//button[contains(@aria-label, 'Comments')]", 
                "//ytm-reel-player-overlay-renderer//button[@aria-label='Comments']", 
                "//div[@id='comments-button']"
            ]
            
            for xpath in open_selectors:
                try:
                    btns = self.driver.find_elements(By.XPATH, xpath)
                    for btn in btns:
                        if btn.is_displayed():
                            btn.click()
                            found_section = True
                            time.sleep(2)
                            break
                    if found_section: break
                except:
                    continue
            
            if not found_section:
                print(f"[{self.email}] Could not open Shorts comment section.")

            # 2. Click Placeholder (to activate input)
            # User Short Placeholder: //*[@id="simplebox-placeholder"]
            placeholders = [
                "//*[@id='simplebox-placeholder']", 
                "//div[contains(@class, 'comment-simplebox-renderer')]",
                "//ytm-comment-simplebox-renderer"
            ]
            for xpath in placeholders:
                try:
                    element = WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable((By.XPATH, xpath)))
                    element.click()
                    time.sleep(1)
                    break
                except:
                    continue

            # 3. Type and Submit
            self._type_and_send_comment(text)
            
        except Exception as e:
            print(f"[{self.email}] Error in Short comment: {e}")

    def post_comment_long(self, text):
        print(f"[{self.email}] Posting comment (Long method): {text}")
        try:
            # 1. Open Comment Section (If collapsed)
            found_section = False
            open_selectors = [
                "//*[@id='app']/div[2]/ytm-watch/div[2]/ytm-single-column-watch-next-results-renderer/div/ytm-item-section-renderer/lazy-list/yt-video-metadata-carousel-view-model",
                "//ytm-comment-section-renderer/button", 
                "//button[.//span[contains(text(), 'Comments')]]",
                "//div[contains(@class, 'comment-section-header')]"
            ]
            for xpath in open_selectors:
                try:
                    btns = self.driver.find_elements(By.XPATH, xpath)
                    for btn in btns:
                        if btn.is_displayed():
                            btn.click()
                            found_section = True
                            time.sleep(2)
                            break
                    if found_section: break
                except:
                    pass
            
            # 2. Find Input directly or via placeholder
            # User provided Long Placeholder: //*[@id="simplebox-placeholder"]
            placeholders = [
                "//*[@id='simplebox-placeholder']", # User Long Placeholder
                "//div[@class='comment-simplebox-renderer']",
                "//ytm-comment-simplebox-renderer"
            ]
            for xpath in placeholders:
                try:
                    if self.driver.find_elements(By.XPATH, xpath):
                        self.driver.find_element(By.XPATH, xpath).click()
                        time.sleep(1)
                        break
                except:
                    pass

            self._type_and_send_comment(text)

        except Exception as e:
            print(f"[{self.email}] Error in Long comment: {e}")

    def _type_and_send_comment(self, text):
        # Shared typing logic
        input_box = None
        # User Long Input: //*[@id="contenteditable-root"]
        input_selectors = [
            "//*[@id='app']/panel-container/ytm-engagement-panel/ytm-engagement-panel-section-list-renderer/div/div/div[2]/ytm-section-list-renderer/lazy-list/ytm-item-section-renderer/ytm-comments-header-renderer/ytm-comment-simplebox-renderer/div/textarea",
            "//*[@id='contenteditable-root']", 
            "//textarea",
            "//div[@role='textbox']",
            "//*[@contenteditable='true']"
        ]

        for xpath in input_selectors:
                try:
                    inputs = self.driver.find_elements(By.XPATH, xpath)
                    for inp in inputs:
                        if inp.is_displayed():
                            input_box = inp
                            break
                    if input_box: break
                except:
                    continue
        
        if input_box:
            # Fix for "ChromeDriver only supports characters in the BMP" (Emojis)
            try:
                # Try simple send_keys first (if no emojis or compatible)
                input_box.clear()
                input_box.send_keys(text)
            except Exception as e:
                if "BMP" in str(e):
                    # Fallback to JS for emojis
                    try:
                        self.driver.execute_script("""
                            var elm = arguments[0];
                            var txt = arguments[1];
                            if (elm.tagName === 'INPUT' || elm.tagName === 'TEXTAREA') {
                                elm.value = txt;
                            } else {
                                elm.innerText = txt;
                            }
                            elm.dispatchEvent(new Event('input', { bubbles: true }));
                            elm.dispatchEvent(new Event('change', { bubbles: true }));
                        """, input_box, text)
                        print(f"[{self.email}] Injected text with JS (BMP fix).")
                    except Exception as js_e:
                         print(f"[{self.email}] JS Injection failed: {js_e}")
                else:
                    print(f"[{self.email}] Typing error: {e}")

            time.sleep(1)
            
            # 4. Submit
            submit_selectors = [
                "//*[@id='app']/panel-container/ytm-engagement-panel/ytm-engagement-panel-section-list-renderer/div/div/div[2]/ytm-section-list-renderer/lazy-list/ytm-item-section-renderer/ytm-comments-header-renderer/ytm-comment-simplebox-renderer/div/div/button/span",
                "//button[contains(@aria-label, 'Comment')]",
                "//button[contains(@class, 'comment-simplebox-submit')]",
                "//div[contains(@class, 'comment-action-buttons')]//button",
                "//*[@id='submit-button']//button"
            ]
            
            for xpath in submit_selectors:
                try:
                    btns = self.driver.find_elements(By.XPATH, xpath)
                    for btn in btns:
                        if btn.is_displayed():
                            btn.click()
                            print(f"[{self.email}] Comment posted.")
                            time.sleep(3)
                            return
                except:
                    continue
        else:
                print(f"[{self.email}] Comment input not found.")

    def start_ractive_scroll(self, interval_minutes=1):
        """Scrolls down every interval minutes."""
        def scroll_loop():
            # User request: "from top to bottom" (ពីលើទៅក្រោម)
            # We interpret "interval_minutes" as the TOTAL DURATION to scroll.
            
            total_duration_seconds = int(interval_minutes * 60)
            if total_duration_seconds < 5: total_duration_seconds = 5
            
            try:
                 if self.driver:
                    # 1. Ensure at Top
                    self.driver.execute_script("window.scrollTo(0, 0);")
                    time.sleep(2)
                    
                    # 2. Smooth scroll DOWN
                    print(f"[{self.email}] Scrolling down for {total_duration_seconds}s...")
                    
                    start_time = time.time()
                    while self.running and self.driver:
                        elapsed = time.time() - start_time
                        if elapsed > total_duration_seconds:
                            break
                            
                        try:
                            # Scroll DOWN small amount
                            self.driver.execute_script("window.scrollBy(0, 20);") 
                            time.sleep(0.05) # Smooth scroll
                        except:
                            break
                            
                    print(f"[{self.email}] Finished scrolling down.")
            except Exception as e: 
                print(f"[{self.email}] Scroll error: {e}")
        
        threading.Thread(target=scroll_loop, daemon=True).start()

    def post_video_nav(self):
        if not self.driver: return
        try:
            self.driver.get("https://studio.youtube.com/")
            print(f"[{self.email}] Navigated to Studio.")
        except Exception as e:
            print(f"[{self.email}] Error navigating to post: {e}")

    def close(self):
        self.running = False
        if self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                print(f"[{self.email}] Error quitting driver: {e}")
            finally:
                self.driver = None

    def run_task(self, task_type, **kwargs):
        """Runs the task in a separate thread."""
        def target():
            try:
                self.start_browser(**kwargs)
                
                if task_type == "login":
                     self.login_google()
                elif task_type == "view":
                    # Calculate duration
                    duration = None
                    full_opts = kwargs.get("full_options", {})
                    
                    # Guest Mode (1) = No Time Limit
                    # if full_opts.get("mode") == 1:
                    #     duration = None
                    # elif full_opts.get("view_video"):
                    #     try:
                    #         vf = int(full_opts.get("view_from", 30))
                    #         vt = int(full_opts.get("view_to", 60))
                    #         duration = random.randint(min(vf, vt), max(vf, vt))
                    #     except:
                    #         duration = 30
                    # else:
                    #     duration = 10 # Default short wait for other interactions
                            
                    # Get scroll interval
                    try:
                        scroll_min = float(full_opts.get("scroll_minute", 1))
                    except:
                        scroll_min = 1
                    
                    self.go_to_video(kwargs.get("url"), kwargs.get("ractive"), duration, interaction_opts=full_opts, scroll_interval=scroll_min)
                elif task_type == "post":
                    self.post_video_nav()
            except Exception as e:
                print(f"Error in bot thread: {e}")
                self.close()

        # Check if we should spawn thread or run direct?
        # Always thread to avoid blocking UI.
        # But if thread is already running for 'ractive', what happens?
        # It's fine, multiple threads can interact with driver, but selenium isn't thread-safe.
        # However, Python's Global Interpreter Lock (GIL) and simple calls are usually fine.
        # Ideally, `run_task` should just set state, but simple dispatch is okay here.
        
        self.thread = threading.Thread(target=target)
        self.thread.start()

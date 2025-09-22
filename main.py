from flask import Flask, render_template, request
from selenium import webdriver
from selenium.webdriver.common.by import By
import time, threading, datetime

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    message = ""
    if request.method == "POST":
        username_val = request.form.get("username")
        password_val = request.form.get("password")
        course = request.form.get("course")
        alarm_time = request.form.get("alarm_time")  # HH:MM

        if alarm_time:
            message = f"⏰ Alarm set for {alarm_time}. Selenium will run at that time."
            # Run Selenium later in a background thread
            threading.Thread(
                target=wait_and_run,
                args=(username_val, password_val, course, alarm_time),
                daemon=True
            ).start()
        else:
            message = run_selenium(username_val, password_val, course)

    return render_template("index.html", message=message)


def wait_and_run(username, password, course, alarm_time):
    """Wait until the alarm time, then run Selenium."""
    now = datetime.datetime.now()
    target_time = datetime.datetime.strptime(alarm_time, "%H:%M").replace(
        year=now.year, month=now.month, day=now.day
    )

    # If time already passed today, run tomorrow
    if target_time < now:
        target_time += datetime.timedelta(days=1)

    wait_seconds = (target_time - now).total_seconds()
    print(f"⏳ Waiting {wait_seconds} seconds until {target_time}")
    time.sleep(wait_seconds)

    result = run_selenium(username, password, course)
    print(result)


def run_selenium(username_val, password_val, course):
    try:
        # Setup Chrome with permissions
        chrome_options = webdriver.ChromeOptions()
        prefs = {
            "profile.default_content_setting_values.media_stream_mic": 1,
            "profile.default_content_setting_values.media_stream_camera": 1,
            "profile.default_content_setting_values.geolocation": 1,
            "profile.default_content_setting_values.notifications": 1
        }
        chrome_options.add_experimental_option("prefs", prefs)
        chrome_options.add_experimental_option('detach', True)

        driver = webdriver.Chrome(options=chrome_options)
        driver.get("https://psbacademyedu.blackboard.com/")

        time.sleep(5)
        ok = driver.find_element(By.ID, "agree_button")
        ok.click()
        time.sleep(5)

        # Enter login credentials
        username = driver.find_element(By.NAME, "user_id")
        username.send_keys(username_val)
        time.sleep(4)

        password = driver.find_element(By.NAME, "password")
        password.send_keys(password_val)
        time.sleep(4)

        button = driver.find_element(By.ID, "entry-login")
        button.click()
        time.sleep(8)

        # Navigate to courses
        course_link = driver.find_element(By.CSS_SELECTOR, '[href="https://psbacademyedu.blackboard.com/ultra/course"]')
        course_link.click()
        time.sleep(8)

        # Map course names to selectors
        course_selectors = {
            "Algorithms and Data Structures": '[aria-labelledby="course-name-_16465_1 course-id-_16465_1"]',
            "Human Computer Interaction": '[aria-labelledby="course-name-_16466_1 course-id-_16466_1"]',
            "Web Development": '[aria-labelledby="course-name-_16467_1 course-id-_16467_1"]',
        }

        if course not in course_selectors:
            return f"Course '{course}' not found."

        course_el = driver.find_element(By.CSS_SELECTOR, course_selectors[course])
        course_el.click()
        time.sleep(8)

        # Open dropdown and course room
        drop_down = driver.find_element(By.ID, "sessions-list-dropdown")
        drop_down.click()
        time.sleep(5)

        course_room = driver.find_element(By.ID, "sessions-list")
        course_room.click()
        time.sleep(6)

        # audio_test = driver.find_element(By.XPATH, '//*[@id="dialog-description-audio"]/div[2]/button')
        # audio_test.click()
        # time.sleep(5)
        #
        # video_test = driver.find_element(By.ID, "techcheck-video-ok-button")
        # video_test.click()
        # time.sleep(5)


        return f"✅ Login successful for {username_val}, course opened: {course}"

    except Exception as e:
        return f"❌ Error during Selenium automation: {e}"


if __name__ == "__main__":
    app.run(debug=True)

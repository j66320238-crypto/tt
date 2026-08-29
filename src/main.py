import argparse
import os
import random
import sys
import time
import traceback
from datetime import date, datetime

from selenium import webdriver
from selenium.common.exceptions import SessionNotCreatedException

from constants import USER_DATA_DIR, PROFILE_NAME, ROOT

LOGS_DIR = os.path.join(ROOT, "logs")
LAST_SUCCESS_FILE = os.path.join(LOGS_DIR, "last_success.txt")

# In --auto mode, wait a random amount of time after logon before starting,
# so the run does not happen at the exact same moment every day.
AUTO_START_DELAY_INTERVAL = (60, 300)  # seconds


def build_driver() -> webdriver.Edge:
	options = webdriver.EdgeOptions()

	options.add_experimental_option("excludeSwitches", ["enable-automation"])
	options.add_experimental_option('useAutomationExtension', False)
	options.add_argument("--disable-blink-features=AutomationControlled")
	options.add_argument(f"--user-data-dir={USER_DATA_DIR}")
	options.add_argument(f"--profile-directory={PROFILE_NAME}")

	# Keep the page fully alive even when the window is minimized or covered.
	# Without these, Chromium throttles rendering/timers for occluded windows
	# and Selenium interactions start failing mid-run.
	options.add_argument("--disable-background-timer-throttling")
	options.add_argument("--disable-backgrounding-occluded-windows")
	options.add_argument("--disable-renderer-backgrounding")

	# NOTE: Chromium only honours the LAST --disable-features flag, so all
	# disabled features must live in this single argument.
	#  - CalculateNativeWinOcclusion: keeps minimized windows rendering.
	#  - msSeamlessWebToBrowserSignIn / msImplicitSignin / msWebSignIn:
	#    stops Edge from silently signing Bing into the WINDOWS-level
	#    Microsoft account. Without this, signing out on bing.com is
	#    useless: Edge re-signs the OS account back in on every launch,
	#    which makes it impossible to farm on a secondary account.
	options.add_argument(
		"--disable-features=CalculateNativeWinOcclusion,"
		"msSeamlessWebToBrowserSignIn,msImplicitSignin,msWebSignIn,"
		"msSeamlessWebToBrowserSignInSilent"
	)

	# Skip the first-run UI that offers to attach the Windows account.
	options.add_argument("--no-first-run")

	return webdriver.Edge(options=options)


def friendly_driver_error() -> None:
	"""Driver/session error ko Hinglish me explain karta hai — bina traceback
	ke user ko pata chalta hai kya karna hai."""
	print("""
[ERROR] Microsoft Edge browser launch nahi ho paya.

Aam wajah + fix:
  1) Purana Edge/driver process chal raha hai → CMD me:
       taskkill /f /im msedgedriver.exe
       taskkill /f /im msedge.exe
     phir is script ko dobara chalao.
  2) Edge ka naya update hua + purana cached driver → ye folder delete karo:
       %USERPROFILE%\\.cache\\selenium
     (agle run pe Selenium fresh matching driver download karega)
  3) Antivirus ne driver block kiya → AV me is folder ko exclusion do.
  4) Edge install hi nahi hai → microsoft.com/edge se install karo.

Zyaada detail: FIX_DRIVER_ERROR.md kholo.
""")


def already_succeeded_today() -> bool:
	try:
		with open(LAST_SUCCESS_FILE, "r") as f:
			return f.read().strip() == date.today().isoformat()
	except OSError:
		return False


def mark_success():
	os.makedirs(LOGS_DIR, exist_ok=True)

	with open(LAST_SUCCESS_FILE, "w") as f:
		f.write(date.today().isoformat())


def redirect_output_to_logfile():
	os.makedirs(LOGS_DIR, exist_ok=True)

	log_path = os.path.join(LOGS_DIR, f"run_{date.today().isoformat()}.log")
	log_file = open(log_path, "a", buffering=1, encoding="utf-8")

	sys.stdout = log_file
	sys.stderr = log_file

	print(f"\n===== Run started {datetime.now().isoformat(timespec='seconds')} =====")


def run_signin_mode():
	print("Browser khul raha hai...")
	print("1. bing.com par Microsoft account se sign in karo")
	print("2. rewards.bing.com par bhi sign in karo")
	print("3. (EU users) consent banner accept karo")

	try:
		driver = build_driver()
	except SessionNotCreatedException:
		friendly_driver_error()
		return

	driver.get("https://rewards.bing.com/")

	input("\nSign-in complete hone ke baad yahan Enter dabao... ")

	driver.quit()
	print("Done! Ab run.bat (manual) ya install_autorun.bat (auto) use karo.")


def run_tasks(auto_mode: bool):
	import rewards_tasks

	try:
		driver = build_driver()
	except SessionNotCreatedException:
		friendly_driver_error()
		return

	try:
		rewards = rewards_tasks.RewardsTaskUtils(driver)

		# Small human-like warm-up pause after the page opens.
		time.sleep(random.uniform(4, 9))

		rewards.complete_all_tasks()
		mark_success()
	except Exception:
		print("[FATAL] Run crashed:")
		traceback.print_exc()

		# Crash hone par bhi screenshot save — debug me kaam aata hai.
		try:
			os.makedirs(LOGS_DIR, exist_ok=True)
			driver.save_screenshot(os.path.join(LOGS_DIR, f"crash_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"))
			print(f"[DEBUG] Crash screenshot: logs\\crash_*.png")
		except Exception:
			pass
	finally:
		if auto_mode:
			time.sleep(random.uniform(3, 6))
			try:
				driver.quit()
			except Exception:
				pass
		else:
			input("Press Enter to exit...")
			driver.quit()


def main():
	parser = argparse.ArgumentParser(
		description="MS Rewards points farmer (Windows + Edge)"
	)
	parser.add_argument("--auto", action="store_true", help="unattended scheduled run: log to file, once per day, random start delay, auto-close")
	parser.add_argument("--signin", action="store_true", help="open the browser profile for first-time Microsoft sign-in")
	args = parser.parse_args()

	if args.signin:
		run_signin_mode()
		return

	if args.auto:
		redirect_output_to_logfile()

		if already_succeeded_today():
			print("[INFO] Aaj ka run pehle hi ho chuka hai, skip kar rahe hain.")
			return

		delay = random.uniform(*AUTO_START_DELAY_INTERVAL)
		print(f"[INFO] Random start delay: {int(delay)}s")
		time.sleep(delay)

	run_tasks(auto_mode=args.auto)


if __name__ == "__main__":
	main()

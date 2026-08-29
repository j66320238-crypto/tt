from selenium.common.exceptions import WebDriverException, JavascriptException
from selenium import webdriver


def is_ghost_tab_url(url: str) -> bool:
	"""Ghost/Edge internal new-tab URLs recognize karo.

	Ye URLs har Edge build me alag-alag params lete hain (feed_dis, PC=...),
	isliye exact match ke bajaye substring se check karte hain. Ghost tab hone
	pe tab close nahi hota (Edge ka internal page hota hai) — bas usko
	ignore karte hain, warning ke liye nahi.
	"""
	return "ntp.msn.com/edge/ntp" in (url or "")

class TabUtils:
	def __init__(self, driver: webdriver.Edge):
		self.driver = driver
		self.problematic_tabs = set()

	def ensure_focus(self):
		try:
			self.driver.execute_script("""
Object.defineProperty(document, 'hidden', { get: () => false });
Object.defineProperty(document, 'visibilityState', { get: () => 'visible' });
Document.prototype.hasFocus = function() { return true; };
window.hasFocus = function() { return true; };
document.dispatchEvent(new Event('visibilitychange'));
""")
		except JavascriptException: pass # it's probably a property redef exc

	def switch_to_other_tab(self):
		current_window = self.driver.current_window_handle

		for handle in self.driver.window_handles:
			if handle != current_window and handle not in self.problematic_tabs:
				self.driver.switch_to.window(handle)

				if is_ghost_tab_url(self.driver.current_url):
					print(f"[INFO] Found ghost tab with handle {handle} and URL {self.driver.current_url}.")
					continue

				self.ensure_focus()
				return

	def close_all_other_tabs(self, exceptions: list[str] = None):
		if exceptions is None:
			exceptions = [self.driver.current_window_handle]

		switch_back_to = exceptions[0]

		for handle in self.driver.window_handles:
			if handle not in exceptions and handle not in self.problematic_tabs:
				self.driver.switch_to.window(handle)

				if is_ghost_tab_url(self.driver.current_url):
					print(f"[INFO] Found ghost tab with handle {handle} and URL {self.driver.current_url}, not closing.")
					continue

				tab_url = self.driver.current_url

				try:
					self.driver.close()
					print(f"[INFO] Closed tab with handle {handle} and URL {tab_url}.")

				except WebDriverException:
					print(f"[WARNING] Could not close tab with handle {handle} and URL {tab_url}.")
					self.problematic_tabs.add(handle)
					pass

		self.driver.switch_to.window(switch_back_to)
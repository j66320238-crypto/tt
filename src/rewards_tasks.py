import os
import random
import time
from typing import Callable
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException, NoSuchElementException
import tab_utils
import llm_utils
import mouse_trajectory
import mimic_typing
import element_selectors

from constants import ROOT

VISUAL_SEARCH_IMAGE_PATH = os.path.join(ROOT, "visual_search.jpg")

class RewardsTaskUtils:
	def __init__(self, driver: webdriver.Edge):
		self.driver = driver

		self.driver.get("https://rewards.bing.com/")

		self.tab_utils = tab_utils.TabUtils(driver)
		self.tab_utils.ensure_focus()

		self.mouse = mouse_trajectory.MouseUtils(driver)
		self.keyboard = mimic_typing.KeyboardUtils(driver)
		self.elements = element_selectors.ElementSelectionUtils(driver)

	def find_element(self, xpath: str):
		return self.driver.find_element(By.XPATH, xpath)

	def wait_for_element(self, element_getter: Callable[[], WebElement | list[WebElement]], timeout: int = 10) -> WebElement | list[WebElement]:
		def condition(_: webdriver.Edge):
			try:
				element_or_elements = element_getter()

				return element_or_elements
			except:
				return False

		return WebDriverWait(self.driver, timeout).until(condition)

	def switch_to_earn_page(self):
		self.move_to_and_click(self.elements.get_earn_tab())

	def switch_to_dashboard(self):
		self.move_to_and_click(self.elements.get_dashboard_tab())

	def move_to_and_click(self, elem: WebElement):
		self.mouse.move_to_element(elem)
		self.mouse.human_like_click()

	def click_with_stale_retry(self, element_getter: Callable[[], WebElement], retries: int = 4):
		"""Stale-proof click: har attempt pe element FRESH re-find hota hai.

		Rewards ka UI React se re-render hota hai — panel ke khulte hi purane
		references stale ho jate hain (StaleElementReferenceException). Isliye
		click karne se pehle lookup dobara hota hai, aur stale hone pe retry
		hoti hai. Last resort: JavaScript click (mouse simulation se zyada
		reliable) — ye kabhi fail nahi hota.
		"""
		last_exc = None

		for attempt in range(1, retries + 1):
			try:
				elem = element_getter()
				self.move_to_and_click(elem)
				return
			except StaleElementReferenceException as exc:
				last_exc = exc
				print(f"[WARNING] Stale element (attempt {attempt}/{retries}), re-finding...")
				time.sleep(random.uniform(0.8, 1.6))

		# Last resort: fresh lookup + JS click.
		try:
			elem = element_getter()
			self.driver.execute_script("arguments[0].click();", elem)
			print("[WARNING] JS click fallback used (stale retries exhausted).")
			return
		except Exception as exc:
			last_exc = exc

		raise last_exc

	def wait_for_then_click(self, element_getter: Callable[[], WebElement], timeout: int = 10):
		self.click_with_stale_retry(lambda: self.wait_for_element(element_getter, timeout))

	def complete_bing_daily_set(self, expected_activities: int = 3):
		self.switch_to_earn_page()

		self.wait_for_then_click(self.elements.get_open_daily_set_button)

		# The panel hydrates progressively, so the first non-empty snapshot can
		# hold fewer than 3 activities. wait_for_element returns on the first
		# truthy result, so a 1-element list satisfied it and indexing [1] and
		# [2] then raised IndexError, taking the whole task down. Wait for the
		# full set instead, and if it never fills, work with what is there.
		def full_activity_list():
			activities = self.elements.get_daily_set_elements()

			return activities if len(activities) >= expected_activities else False

		daily_set_links = None

		try:
			daily_set_links = self.wait_for_element(full_activity_list, timeout=45)
		except TimeoutException:
			# Panel ne pura set nahi dikhaya (e.g. sirf 1/3). Ek baar band karke
			# dobara kholo — hydration dhundh aa sakti hai. Phir bhi kam hua
			# toh jo mila uske saath aage badho (1 activity bhi points deti hai).
			print("[WARNING] Daily set panel ne pura set nahi dikhaya — close + reopen retry...")

			try:
				self.click_with_stale_retry(self.elements.get_generic_sidebar_close_button, retries=2)
				time.sleep(random.uniform(1.5, 2.5))
				self.wait_for_then_click(self.elements.get_open_daily_set_button)
				daily_set_links = self.wait_for_element(full_activity_list, timeout=20)
			except Exception as exc:
				print(f"[WARNING] Daily set reopen retry failed ({type(exc).__name__}), jo mila usse aage badh rahe hain.")
				daily_set_links = None

		if not daily_set_links:
			try:
				daily_set_links = self.elements.get_daily_set_elements()
			except (NoSuchElementException, TimeoutException):
				print("[WARNING] Daily set panel khol nahi paaye — is task ko skip kar rahe hain.")
				return

		if not daily_set_links:
			print("[WARNING] Daily set panel khali hai — is task ko skip kar rahe hain.")
			return

		print(f"[INFO] Daily set activities: {len(daily_set_links)}")

		# Re-read the panel per index: clicking an activity can re-render it and
		# stale the captured references.
		for index in range(len(daily_set_links)):
			# Stale-proof: fresh lookup + retry har click pe (JS click fallback).
			try:
				self.click_with_stale_retry(
					lambda: self.elements.get_daily_set_elements()[index]
				)
			except (IndexError, NoSuchElementException):
				print(f"[WARNING] Daily set activity #{index + 1} re-render me gayab — skip.")
				break

			time.sleep(random.uniform(2, 3))
			self.driver.switch_to.window(self.driver.current_window_handle) # refocus on the main tab

		self.tab_utils.close_all_other_tabs()

	def complete_explore_on_bing_tasks(self):
		self.switch_to_earn_page()

		explore_on_bing_links = self.elements.get_explore_on_bing_elements()

		if not explore_on_bing_links:
			# Raise rather than return, so complete_all_tasks reports this as
			# [SKIP]. Returning quietly made it print [OK] for a task that never
			# ran, which is exactly the kind of false success a scheduled run
			# must not produce.
			raise NoSuchElementException("no Explore on Bing section in this UI variant")

		for card in explore_on_bing_links:
			desc = self.elements.extract_card_descriptions(card)
			query = llm_utils.get_search_query_from_task_description(desc)

			self.move_to_and_click(card)
			self.tab_utils.switch_to_other_tab()

			self.wait_for_element(self.elements.get_bing_search_bar)

			# search bar should be auto-focused

			self.keyboard.send_keys(f"{query} -noai{Keys.ENTER}")

			time.sleep(random.uniform(3, 7))

			self.tab_utils.switch_to_other_tab()
			self.tab_utils.close_all_other_tabs()

		time.sleep(random.uniform(1, 2)) # allow card statuses to update

		for card in explore_on_bing_links:
			if not self.elements.card_is_complete(card):
				print(f"[WARNING] Explore on Bing Card [desc={self.elements.extract_card_descriptions(card)!r}] is not complete after searching. Please check manually.")

	def complete_visual_search(self):
		self.switch_to_earn_page()

		self.wait_for_then_click(self.elements.get_open_visual_search_sidebar)

		self.wait_for_then_click(self.elements.get_search_now_link_from_visual_search_sidebar)

		self.tab_utils.switch_to_other_tab()

		self.wait_for_then_click(self.elements.get_visual_search_button)

		file_input = self.wait_for_element(self.elements.get_visual_search_file_input)

		file_input.send_keys(VISUAL_SEARCH_IMAGE_PATH)

		# Upload ke baad results aane ka wait — 4-7 sec ka natural pause
		# (picture search me insaan bhi results dekhne me time leta hai).
		time.sleep(random.uniform(4, 7))

		self.tab_utils.switch_to_other_tab()
		self.tab_utils.close_all_other_tabs()

	def complete_misc_cards(self):
		self.switch_to_earn_page()

		misc_cards: list[WebElement] = self.wait_for_element(self.elements.get_all_misc_cards)

		for card in misc_cards:
			self.mouse.wheel_scroll_element_into_view(card)

			if not self.elements.card_is_complete(card) and self.elements.get_card_point_value(card) > 0:
				self.move_to_and_click(card)
				time.sleep(random.uniform(1, 2))
				self.driver.switch_to.window(self.driver.current_window_handle)

		for card in misc_cards:
			if not self.elements.card_is_complete(card) and self.elements.get_card_point_value(card) > 0:
				print(f"[WARNING] Misc Card [desc={self.elements.extract_card_descriptions(card)!r}] is not complete after clicking. Please check manually.")

		self.tab_utils.close_all_other_tabs()

		self.mouse.wheel_scroll_to_top()

	def complete_extra_cards(self):
		"""'Popular now' / 'Trending' jaise extra cards (best effort).

		Kuch variants me extra point cards #moreactivities ke bahar hote hain
		(aleag section). Ye unhe dhunta hai aur incomplete cards ko click karta
		hai. Kuch na mile toh kuch nahi hota — run kabhi nahi rukta.
		"""
		self.switch_to_earn_page()

		try:
			extra_cards = self.elements.get_all_extra_cards()
		except Exception as exc:
			print(f"[SKIP] Extra cards: lookup failed ({type(exc).__name__})")
			return

		done = 0

		for card in extra_cards:
			try:
				if self.elements.card_is_complete(card):
					continue

				if self.elements.get_card_point_value(card) <= 0:
					continue

				self.mouse.wheel_scroll_element_into_view(card)
				self.move_to_and_click(card)
				done += 1
				time.sleep(random.uniform(1, 2))
				self.driver.switch_to.window(self.driver.current_window_handle)
			except StaleElementReferenceException:
				continue
			except (NoSuchElementException, TimeoutException):
				continue

		print(f"[INFO] Extra cards: {len(extra_cards)} mili, {done} click ki gayi")

		self.tab_utils.close_all_other_tabs()
		self.mouse.wheel_scroll_to_top()

	def complete_required_searches(self, max_rounds: int = 6):
		# Points per search are not fixed. Some markets award 3 rather than 5,
		# the daily maximum itself changes (observed 15, 30 and 60 on the same
		# account within one day, with the counter resetting), and daily set and
		# card searches count towards the same quota. A single up front division
		# therefore leaves points on the table and still reports success.
		# Measure, search, measure again.
		points_earned, max_pts = self.read_search_points()

		print(f"[INFO] Search points before: {points_earned}/{max_pts}")

		for round_number in range(1, max_rounds + 1):
			if points_earned >= max_pts:
				break

			# Assume the lower known rate so a round never overshoots by much.
			searches = max(1, (max_pts - points_earned) // 3)

			self.run_search_batch(searches)

			previous = points_earned
			points_earned, max_pts = self.read_search_points()

			print(f"[INFO] Round {round_number}: {searches} searches -> {points_earned}/{max_pts}")

			if points_earned <= previous:
				print("[WARNING] Round produced no points, stopping instead of searching pointlessly.")
				break

		if points_earned < max_pts:
			print(f"[WARNING] Search quota not filled: {points_earned}/{max_pts}")
		else:
			print(f"Search quota complete: {points_earned}/{max_pts}")

	def read_search_points(self):
		"""Open the points breakdown, read the Bing search row, close it again."""
		self.switch_to_earn_page()

		# 30s rather than the default 10s: this runs after the earlier tasks have
		# navigated away, so the earn page re-renders from scratch first and the
		# breakdown button regularly needs longer than 10s to appear. Timing out
		# here skipped the entire search task while points were still available.
		self.wait_for_then_click(self.elements.get_points_breakdown_button, timeout=30)

		close_btn = self.wait_for_element(self.elements.get_close_button_on_points_breakdown, timeout=15)

		points_earned, max_pts = self.elements.get_points_earned_from_searches_on_points_breakdown()

		try:
			self.move_to_and_click(close_btn)
		except Exception:
			pass

		return points_earned, max_pts

	def _occasionally_open_result(self, probability: float = 0.14):
		"""Kabhi-kabhi pehla search result kholke padhta hai (insaan jaise),
		phir wapas aa jata hai. Sirf bing search results page pe hota hai."""
		if random.random() > probability:
			return

		if not (self.driver.current_url or "").startswith("https://www.bing.com/search"):
			return

		try:
			links = self.driver.find_elements(By.CSS_SELECTOR, "#b_results h2 a")

			if not links:
				return

			self.move_to_and_click(links[0])
			time.sleep(random.uniform(1.5, 4.5))
			self.driver.back()
			time.sleep(random.uniform(1, 2))
			self.tab_utils.ensure_focus()
			print("[INFO] Ek result padh ke wapas aa gaye (human-like dwell)")
		except Exception:
			pass

	def human_result_dwell(self):
		"""Linger on a results page the way a person skimming results does.

		A fixed sub-second gap between searches is the single most bot-like
		signal this script used to emit (and rapid-fire searches often do not
		get credited at all). Instead: read for a few seconds, usually scroll
		down a little, sometimes take a longer 'actually reading' pause.
		"""
		time.sleep(random.uniform(2, 5))

		if random.random() < 0.7:
			# Skim down the results in a few wheel notches.
			from selenium.webdriver.common.action_chains import ActionChains

			for _ in range(random.randint(2, 5)):
				ActionChains(self.driver).scroll_by_amount(0, random.randint(120, 340)).perform()
				time.sleep(random.uniform(0.3, 1.1))

			time.sleep(random.uniform(1, 3))
			self.mouse.wheel_scroll_to_top()

		# Kabhi-kabhi ek result khud kholke padhta hai (human-like).
		self._occasionally_open_result()

		if random.random() < 0.12:
			# Occasionally get absorbed in a result for a while.
			time.sleep(random.uniform(12, 30))
		else:
			time.sleep(random.uniform(2, 7))

	def run_search_batch(self, count: int):
		self.driver.get("https://www.bing.com/")
		self.tab_utils.ensure_focus()

		self.wait_for_element(self.elements.get_bing_search_bar)

		# search bar should be auto-focused

		for i, query in enumerate(
			llm_utils.get_related_search_queries(
				llm_utils.get_random_noun(), num_queries=count
			)
		):
			# Kabhi-kabhi normal query (bina -noai suffix), kabhi suffix ke
			# saath — insaan har baar same pattern nahi rakhta. "-noai" AI
			# answer band karta hai, isliye zyada tar isi ke saath.
			if random.random() < 0.85:
				typed_query = f"{query} -noai"
			else:
				typed_query = query

			self.keyboard.send_keys(f"{typed_query}{Keys.ENTER}")

			self.human_result_dwell()

			# Clear button click — robust: stale/na-milne par 1 retry, phir
			# aage badho (query re-type ho jati hai, run kabhi nahi rukta).
			try:
				self.wait_for_then_click(self.elements.get_clear_bing_search_query_button)
			except (StaleElementReferenceException, TimeoutException) as exc:
				print(f"[WARNING] Clear button issue ({type(exc).__name__}), retrying...")
				try:
					self.click_with_stale_retry(self.elements.get_clear_bing_search_query_button, retries=2)
				except (StaleElementReferenceException, TimeoutException, NoSuchElementException):
					print("[WARNING] Clear button nahi mila — agla query type hote hi update ho jayegi.")

		self.driver.get("https://rewards.bing.com/")
		self.tab_utils.ensure_focus()

	def claim_bonus_points(self, max_rounds: int = 3):
		"""'Ready to claim' bonus claim karo — kuch din me 2-3 claim ek saath
		aate hain, isliye loop me sab nikal leta hai (max 3 rounds)."""
		self.switch_to_dashboard()

		for round_number in range(1, max_rounds + 1):
			try:
				self.click_with_stale_retry(self.elements.get_bonus_button_on_dashboard, retries=2)
			except (TimeoutException, NoSuchElementException):
				if round_number == 1:
					print("[WARNING] Koi 'Ready to claim' bonus nahi mila (normal bhi ho sakta hai).")
				break

			try:
				self.click_with_stale_retry(self.elements.get_claim_bonus_points_button, retries=2)
				print(f"[OK] Bonus claimed (round {round_number})")
			except (TimeoutException, NoSuchElementException) as exc:
				print(f"[WARNING] Round {round_number}: claim button nahi mila ({type(exc).__name__}).")
				break

			time.sleep(random.uniform(1.5, 3))

	def complete_all_tasks(self):
		# Each task is run independently. The Rewards UI differs by market and
		# changes between deploys, so a task the current variant does not ship
		# must not take the remaining ones down with it.
		steps = (
			("Bing daily set", self.complete_bing_daily_set),
			("Explore on Bing", self.complete_explore_on_bing_tasks),
			("Visual search", self.complete_visual_search),
			("Misc cards", self.complete_misc_cards),
			("Extra cards (popular/trending)", self.complete_extra_cards),
			("Required searches", self.complete_required_searches),
			# Searches complete hone ke baad kuch cards + bonus unlock hote hain.
			("Misc cards (2nd pass)", self.complete_misc_cards),
			("Extra cards (2nd pass)", self.complete_extra_cards),
			("Bonus points", self.claim_bonus_points),
		)

		for name, step in steps:
			try:
				step()
				print(f"[OK] {name}")
			except (NoSuchElementException, TimeoutException) as exc:
				print(f"[SKIP] {name}: not available in this UI variant ({type(exc).__name__})")
			except Exception as exc:
				print(f"[FAIL] {name}: {type(exc).__name__}: {exc}")

			# Leave a clean tab state behind for the next task.
			try:
				self.tab_utils.close_all_other_tabs()
			except Exception:
				pass

			# Tasks ke beech chhota natural pause (insaan ek kaam se dusre
			# kaam pe jaata hai turant nahi).
			time.sleep(random.uniform(0.6, 1.6))

		# Run ke end me points ka summary log karo (sirf reporting — kuch claim
		# nahi hota).
		self.log_points_summary()

	def log_points_summary(self):
		"""Run khatam hone ke baad points breakdown kholke total print karta
		hai — aapko dikhega kitne points mile. Isme kuch claim nahi hota."""
		try:
			self.switch_to_earn_page()
			self.wait_for_then_click(self.elements.get_points_breakdown_button, timeout=30)
			sidebar = self.elements.get_sidebar_section()
			time.sleep(random.uniform(1, 2))

			lines = [line.strip() for line in (sidebar.text or "").splitlines() if line.strip()]

			print("\n===== POINTS SUMMARY =====")
			for line in lines[:25]:
				print(f"  {line}")
			print("==========================\n")

			try:
				self.click_with_stale_retry(self.elements.get_close_button_on_points_breakdown, retries=2)
			except Exception:
				pass
		except Exception as exc:
			print(f"[WARNING] Points summary nahi mila: {type(exc).__name__}")
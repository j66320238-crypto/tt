import random
from typing import Iterable
from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

FIRST_INTERVAL = (0.0, 0.1)
SECOND_INTERVAL = (0.1, 0.2)
THIRD_INTERVAL = (0.2, 0.4)

FIRST_INTERVAL_PROBABILITY = 0.377
SECOND_INTERVAL_PROBABILITY = 0.5492
THIRD_INTERVAL_PROBABILITY = 1 - (FIRST_INTERVAL_PROBABILITY + SECOND_INTERVAL_PROBABILITY)

# Occasionally hit an adjacent key, notice the mistake, backspace and correct
# it -- the way real typists do. Kept rare so queries still type quickly.
TYPO_PROBABILITY = 0.035

QWERTY_ADJACENT = {
	'a': 'qs', 'b': 'vn', 'c': 'xv', 'd': 'sf', 'e': 'wr', 'f': 'dg',
	'g': 'fh', 'h': 'gj', 'i': 'uo', 'j': 'hk', 'k': 'jl', 'l': 'k',
	'm': 'n', 'n': 'bm', 'o': 'ip', 'p': 'o', 'q': 'wa', 'r': 'et',
	's': 'ad', 't': 'ry', 'u': 'yi', 'v': 'cb', 'w': 'qe', 'x': 'zc',
	'y': 'tu', 'z': 'x'
}

class KeyboardUtils:
	def __init__(self, driver: webdriver.Edge):
		self.driver = driver

	def random_key_pause(self, actions: ActionChains):
		interval = random.choices(
			[FIRST_INTERVAL, SECOND_INTERVAL, THIRD_INTERVAL],
			weights=[FIRST_INTERVAL_PROBABILITY, SECOND_INTERVAL_PROBABILITY, THIRD_INTERVAL_PROBABILITY]
		)[0]

		actions.pause(random.uniform(interval[0], interval[1]))

	def send_keys(self, keys: Iterable[str]):
		actions = ActionChains(self.driver, duration=0)

		keys = list(keys)

		# Har query ke liye alag typing "mood": kuch queries tez type hoti
		# hain, kuch slow (real insaan har baar same speed nahi rakhta).
		speed_mood = random.uniform(0.8, 1.35)

		def scaled_pause(lo: float, hi: float):
			actions.pause(random.uniform(lo, hi) * speed_mood)

		# Type shuru karne se pehle chhota "sochne" wala pause — insaan query
		# padhkar type karta hai, turant nahi.
		actions.pause(random.uniform(0.25, 0.9))

		# Beech me kabhi-kabhi lamba gap (dhyan hatta hai / soch lia).
		think_index = random.randint(2, max(3, len(keys) // 2)) if len(keys) > 6 else -1

		for index, key in enumerate(keys):
			if index == think_index and random.random() < 0.35:
				scaled_pause(0.7, 1.9)

			if (
				key in QWERTY_ADJACENT
				and random.random() < TYPO_PROBABILITY
			):
				# Type the wrong neighbouring key first...
				actions.send_keys(random.choice(QWERTY_ADJACENT[key]))
				self.random_key_pause(actions)

				# ...a short "oops" moment before noticing...
				actions.pause(random.uniform(0.15, 0.45))

				# ...then fix it.
				actions.send_keys(Keys.BACKSPACE)
				self.random_key_pause(actions)

			actions.send_keys(key)

			if key == " ":
				# Word ke beech me insaan zyada rukta hai.
				scaled_pause(0.18, 0.55)
			elif key == Keys.ENTER:
				actions.pause(random.uniform(0.12, 0.3))
			else:
				self.random_key_pause(actions)

		actions.perform()

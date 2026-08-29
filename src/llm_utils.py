from typing import Generator
import os
import random
import ollama

from constants import ROOT

DEFAULT_SYSTEM_PROMPT_FOR_SEARCH_QUEST = (
	"You are a helpful assistant tasked with creating a search query based on a directive. "
	"Output nothing but the search query you create, and do not include any additional commentary or explanation. "
	"Do not include any labels or quotes. "
	"The search query must be the only output, and do not format the query as an imperative to 'search for' something. "
	"Imagine that your output will be fed directly into a search engine as you provide it. "
	"For example, if the directive is 'Search on Bing for the latest news about space exploration', you might output 'latest news space exploration'. "
	"Outputting 'search on Bing for the latest news about space exploration' or 'search bing.com/news for space exploration' would be incorrect, "
	"as those answers include instructions to perform a search rather than just the search query itself. "
	"Additionally, be specific, e.g. if a prompt asks you to search for vacation flights, include "
	"a specific destination rather than just searching 'vacation flights'. The current year is 2026. "
	"Make your query concise, ideally 6 words or less, and do not include any punctuation. "
)

DEFAULT_USER_PROMPT_FOR_SEARCH_QUEST_WITHOUT_DESC = """Base your search query on the following task description: """

DEFAULT_SYSTEM_PROMPT_FOR_SEARCH_POINTS = (
	"The user is interested in learning more about topics related to a word that will be given to you. "
	"Your task is to come up with subsequent search queries that relate to each other, each one branching out "
	"from the previous one so that the user can explore a topic in depth. Your first search query should be "
	"based on the word that the user gives you, and each subsequent search query should be at least remotely based on the previous ones. "
	"Output only the single search query you come up with and do not include any additional commentary or explanation. Do not include any labels or quotes. "
	"The search queries should ideally be short (6 words max) and do not need to be fully fledged questions, but they should be unique. The current year is 2026."
)

DEFAULT_USER_PROMPT_FOR_SEARCH_POINTS_WITHOUT_DESC = """Generate the first search query based on the following word: """

USER_PROMPT_FOR_SEARCH_QUERY_CONTINUATION = """Generate the next search query."""

# ---------------------------------------------------------------------------
# Offline fallback: used only when Ollama is unreachable / not signed in, so
# an unattended run still completes instead of dying on the LLM step.
# ---------------------------------------------------------------------------

FALLBACK_QUERY_TEMPLATES = [
	"best {noun} 2026",
	"how to choose a {noun}",
	"{noun} price in india",
	"{noun} vs alternatives comparison",
	"history of the {noun}",
	"{noun} latest news",
	"top 10 {noun} facts",
	"benefits of {noun}",
	"how does a {noun} work",
	"{noun} buying guide",
	"interesting facts about {noun}",
	"{noun} for beginners",
	"common {noun} problems",
	"{noun} maintenance tips",
	"future of {noun} technology",
	"{noun} reviews reddit",
	"cheapest {noun} online",
	"{noun} diy ideas",
	"why is {noun} popular",
	"{noun} explained simply",
]

_STOPWORDS = {
	"search", "bing", "for", "the", "on", "a", "an", "to", "your", "you",
	"about", "of", "and", "find", "look", "up", "with", "using", "use",
}


def _fallback_query_from_description(task_description: str) -> str:
	words = [
		w.strip(".,!?:;\"'()").lower()
		for w in task_description.split()
	]

	kept = [w for w in words if w and w not in _STOPWORDS]

	return " ".join(kept[:6]) if kept else "interesting news today"


def _fallback_related_queries(seed_word: str, num_queries: int):
	templates = random.sample(
		FALLBACK_QUERY_TEMPLATES,
		k=min(num_queries, len(FALLBACK_QUERY_TEMPLATES))
	)

	for i in range(num_queries):
		noun = seed_word if i < len(templates) // 2 else get_random_noun()
		template = templates[i % len(templates)]

		yield template.format(noun=noun)


# Without an explicit timeout a stalled or cold ollama backend blocks the whole
# run forever, which is fatal for an unattended scheduled run.
_CLIENT = ollama.Client(timeout=180)

MAX_EMPTY_RETRIES = 5

# Test/debug ke liye: Ollama ko bilkul bypass karo (sirf offline fallback).
_FORCE_OFFLINE = False


def force_offline():
	global _FORCE_OFFLINE
	_FORCE_OFFLINE = True


# Model used for query generation. "gemma3:4b" runs fully locally (no Ollama
# account/signin needed, ~3.3 GB download, runs great on any 6GB+ GPU like an
# RTX 4050). If you have an Ollama cloud account you can use "gemma4:cloud".
OLLAMA_MODEL = "gemma3:4b"


def get_ollama_response(messages: list[dict[str, str]], model: str=OLLAMA_MODEL) -> str:
	response = _CLIENT.chat(
		model=model,
		messages=messages
	)

	return response.message.content


def get_nonempty_ollama_response(messages: list[dict[str, str]]) -> str:
	"""Retry a bounded number of times instead of spinning forever on empties."""
	for attempt in range(MAX_EMPTY_RETRIES):
		response = get_ollama_response(messages)

		if response and response.strip():
			return response

		print(f"[WARNING] Empty LLM response, retry {attempt + 1}/{MAX_EMPTY_RETRIES}")

	raise RuntimeError(f"LLM returned nothing usable after {MAX_EMPTY_RETRIES} attempts")

def _get_search_query_from_task_description_via_llm(task_description: str) -> str:
	# compat
	if "lyrics of your favorite song" in task_description.lower(): return "sweet caroline lyrics"

	messages = [
		{
			"role": "system",
			"content": DEFAULT_SYSTEM_PROMPT_FOR_SEARCH_QUEST
		},
		{
			"role": "user",
			"content": DEFAULT_USER_PROMPT_FOR_SEARCH_QUEST_WITHOUT_DESC + task_description
		}
	]

	response = get_nonempty_ollama_response(messages)

	return response.lower()


def get_search_query_from_task_description(task_description: str) -> str:
	if _FORCE_OFFLINE:
		return _fallback_query_from_description(task_description)

	try:
		return _get_search_query_from_task_description_via_llm(task_description)
	except Exception as exc:
		print(f"[WARNING] Ollama unavailable ({type(exc).__name__}), using offline fallback query.")
		return _fallback_query_from_description(task_description)

def get_related_search_queries(seed_word: str, num_queries: int=20) -> Generator[str, None, None]:
	if _FORCE_OFFLINE:
		for query in _fallback_related_queries(seed_word, num_queries):
			yield query
		return

	messages = [
		{
			"role": "system",
			"content": DEFAULT_SYSTEM_PROMPT_FOR_SEARCH_POINTS
		},
		{
			"role": "user",
			"content": DEFAULT_USER_PROMPT_FOR_SEARCH_POINTS_WITHOUT_DESC + seed_word
		}
	]

	produced = 0

	try:
		while produced < num_queries:
			response = get_nonempty_ollama_response(messages)

			yield response.lower()
			produced += 1

			messages.append({
				"role": "assistant",
				"content": response
			})

			messages.append({
				"role": "user",
				"content": USER_PROMPT_FOR_SEARCH_QUERY_CONTINUATION
			})
	except Exception as exc:
		print(f"[WARNING] Ollama unavailable ({type(exc).__name__}), switching to offline fallback queries.")

		for query in _fallback_related_queries(seed_word, num_queries - produced):
			yield query

NOUNS = [
	noun.strip().lower() for noun in open(
		os.path.join(ROOT, "nouns.txt"), "r", encoding="utf-8"
	).read().splitlines()
	if len(noun.strip()) >= 3
]

def get_random_noun() -> str:
	return random.choice(NOUNS)
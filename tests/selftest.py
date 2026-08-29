"""Selftest — bina browser/network ke pure logic verify karta hai.

Windows pe:  python tests/selftest.py
Yahan bash me:  python tests/selftest.py
"""
import os
import random
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
sys.path.insert(0, SRC)

PASS = 0
FAIL = 0


def check(name, fn):
    global PASS, FAIL
    try:
        fn()
        print(f"  [PASS] {name}")
        PASS += 1
    except Exception as exc:
        print(f"  [FAIL] {name}: {type(exc).__name__}: {exc}")
        FAIL += 1


def test_paths_robust():
    import constants

    assert os.path.isdir(constants.ROOT), "ROOT exists"
    assert constants.USER_DATA_DIR.endswith("data-dir"), constants.USER_DATA_DIR
    assert os.path.exists(os.path.join(constants.ROOT, "nouns.txt"))
    assert os.path.exists(os.path.join(constants.ROOT, "visual_search.jpg"))

    import rewards_tasks
    assert rewards_tasks.VISUAL_SEARCH_IMAGE_PATH == os.path.join(constants.ROOT, "visual_search.jpg")
    print(f"      ROOT={constants.ROOT}")


def test_llm_offline_fallback():
    import llm_utils

    llm_utils.force_offline()

    q = llm_utils.get_search_query_from_task_description(
        "Search on Bing for the latest news about space exploration"
    )
    assert isinstance(q, str) and q.strip(), "empty query"
    assert "search" not in q.lower() and "bing" not in q.lower(), f"instruction leaked: {q!r}"

    queries = list(llm_utils.get_related_search_queries("cricket", num_queries=5))
    assert len(queries) == 5, f"expected 5, got {len(queries)}"
    assert all(isinstance(x, str) and x for x in queries)

    # nouns.txt ROOT se load hota hai (kisi bhi cwd se)
    random.seed(42)
    nouns = {llm_utils.get_random_noun() for _ in range(100)}
    assert nouns and all(len(n) >= 3 for n in nouns)
    print(f"      sample: {q!r} | {queries[0]!r} | {len(nouns)} nouns")


def test_mimic_typing_constants():
    import mimic_typing

    total = (
        mimic_typing.FIRST_INTERVAL_PROBABILITY
        + mimic_typing.SECOND_INTERVAL_PROBABILITY
        + mimic_typing.THIRD_INTERVAL_PROBABILITY
    )
    assert abs(total - 1.0) < 1e-9, f"probabilities sum to {total}"
    assert mimic_typing.TYPO_PROBABILITY < 0.1

    for ch, adj in mimic_typing.QWERTY_ADJACENT.items():
        assert ch in "abcdefghijklmnopqrstuvwxyz"
        for a in adj:
            assert a in "abcdefghijklmnopqrstuvwxyz", f"non-letter {a!r}"
    print("      QWERTY map ok, intervals sum=1.0")


def test_bezier_math():
    import mouse_trajectory as mt

    f = mt.get_bezier_path((0, 0), (100, 100))
    assert f(0.0) == (0, 0) and f(1.0) == (100, 100)

    g = mt.get_distorted_bezier_path((0, 0), (50, 50))
    assert g(0.0) == (0, 0) and g(1.0) == (50, 50)

    assert callable(mt.get_final_path_with_fitts_law)
    print("      bezier start/end + distorted endpoints ok")


def test_typing_simulation():
    import mimic_typing

    CAPTURED = []
    class FakeActions:
        def __init__(self, *a, **kw): pass
        def pause(self, t): CAPTURED.append(("pause", float(t))); return self
        def send_keys(self, k): CAPTURED.append(("key", k)); return self
        def perform(self): pass

    mimic_typing.ActionChains = FakeActions

    class Obj: pass
    k = mimic_typing.KeyboardUtils.__new__(mimic_typing.KeyboardUtils)
    k.driver = Obj()
    k.random_key_pause = lambda actions: actions.pause(random.uniform(0.1, 0.4))

    random.seed(7)
    k.send_keys("how to grow tomatoes\ue007")
    keys = [x[1] for x in CAPTURED if x[0] == "key"]
    pauses = [x[1] for x in CAPTURED if x[0] == "pause"]
    assert "".join(keys) == "how to grow tomatoes\ue007"
    assert keys[-1] == "\ue007"
    assert len(pauses) >= len(keys)
    assert 0.15 <= pauses[0] <= 1.3, pauses[0]   # hesitation pause
    print(f"      {len(keys)} chars exact, ENTER last, hesitation={pauses[0]:.2f}s")


def test_click_simulation():
    import mouse_trajectory as mt

    CAPTURED = []
    class FakeActions:
        def __init__(self, *a, **kw): pass
        def pause(self, t): CAPTURED.append(("pause",)); return self
        def move_by_offset(self, x, y): CAPTURED.append(("move",)); return self
        def click(self): CAPTURED.append(("click",)); return self
        def perform(self): pass

    mt.ActionChains = FakeActions

    class Obj: pass
    m = mt.MouseUtils.__new__(mt.MouseUtils)
    m.driver = Obj()

    for seed in (3, 11, 101, 202):
        CAPTURED.clear()
        random.seed(seed)
        m.human_like_click()
        assert CAPTURED[-1][0] == "click", CAPTURED
    print("      4 seeds: hesitation + micro-move(kabhi-kabhi) + click")


def test_ghost_tab_detection():
    import tab_utils

    assert tab_utils.is_ghost_tab_url("https://ntp.msn.com/edge/ntp?locale=en-US&feed_dis=peek&PC=HCTS")
    assert tab_utils.is_ghost_tab_url("https://ntp.msn.com/edge/ntp?fre=1&PC=U531")
    assert not tab_utils.is_ghost_tab_url("https://rewards.bing.com/earn")
    print("      peek/HCTS + U531 variants covered")


def test_tasks_present():
    import rewards_tasks

    for name in (
        "complete_bing_daily_set", "complete_explore_on_bing_tasks",
        "complete_visual_search", "complete_misc_cards", "complete_extra_cards",
        "complete_required_searches", "claim_bonus_points",
        "click_with_stale_retry", "log_points_summary",
        "_occasionally_open_result", "human_result_dwell",
    ):
        assert hasattr(rewards_tasks.RewardsTaskUtils, name), f"missing {name}"
    print("      all task methods present")


def test_cli_help():
    proc = subprocess.run(
        [sys.executable, os.path.join(SRC, "main.py"), "--help"],
        capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert "--auto" in proc.stdout and "--signin" in proc.stdout
    print("      CLI ok (--auto / --signin)")


def main():
    print("Selftest: Rewards Farmer v0.5\n")
    check("paths robust (ROOT-based, kisi bhi cwd se)", test_paths_robust)
    check("llm offline fallback + nouns.txt", test_llm_offline_fallback)
    check("mimic-typing constants + QWERTY map", test_mimic_typing_constants)
    check("bezier / mouse-trajectory math", test_bezier_math)
    check("typing simulation (hesitation + ENTER)", test_typing_simulation)
    check("click simulation", test_click_simulation)
    check("ghost-tab detection", test_ghost_tab_detection)
    check("all task methods present", test_tasks_present)
    check("CLI help", test_cli_help)

    print(f"\n{PASS} passed, {FAIL} failed")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()

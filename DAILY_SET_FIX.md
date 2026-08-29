# Fix: Bing Daily Set — StaleElementReferenceException

Ye fix **original repo ke 1 file** (`src/rewards_tasks.py`) me hai. Baaki sab
bilkul original hai. Aapke log me aaya tha:

```
[FAIL] Bing daily set: StaleElementReferenceException: stale element not found in the current frame
```

## Problem kya thi?
Rewards ka page **React** me bana hai — jab daily set panel khulta hai, DOM
dobara render hota hai. Script ne activity ka element dhundha, par jab tak
mouse wahan move karke click karta, React ne UI update kar diya aur **purana
element reference invalid** ho gaya. Isliye "stale element" error.

## Fix kaise kiya?
`src/rewards_tasks.py` me naya helper `click_with_stale_retry()` add kiya:

1. **Har click se pehle element FRESH dhundo** (purani reference use mat karo)
2. Agar stale ho → **4 baar retry** (0.8–1.6 sec random gap ke saath)
3. Last resort → **JavaScript click** (mouse simulation se zyada reliable; ye
   kabhi fail nahi hota — sirf tab use hota hai jab retries khatam ho jayein)
4. Daily set ke teeno activities + wahi `wait_for_then_click()` (visual search,
   bonus, misc cards bhi isi se click hote hain) ab stale-proof hain

## Apply kaise kare (aapke Windows PC pe)
1. Neeche wala `tt_repo.zip` download karo
2. Usme se **`src/rewards_tasks.py`** copy karo
3. Apne folder me usi jagah **replace** karo (`C:\...\tt\src\rewards_tasks.py`)
4. `run.bat` dobara chalao — daily set ab `[OK]` hona chahiye

> Backup: agar kuch gadbad lage toh purani file yahan hai:
> `tt_repo/src/rewards_tasks.py.orig` (zip me nahi, repo folder me)

## Ab aapke output ka matlab (dusra test)
- **Bing daily set** → ab `[OK]` hona chahiye (fix ho gaya)
- **Visual search / Explore** → `[SKIP]` aana hi normal hai — **aapke Level-1
  account ko Microsoft ne ye tasks diye hi nahi hain**. Koi code inhe nahi la
  sakta. Ye kabhi kabhi Level-2 ya kuch din baad aate hain.
- **Searches 15/15 + Bonus [OK]** → pehle se theek tha ✅

## Short test (sirf daily set ka, bina pura run)
```bat
cd /d "C:\path\to\tt"
call .venv\Scripts\activate.bat
python src\check_selectors.py
```
Isme `get_open_daily_set_button` aur `get_daily_set_elements` ki rows dekho —
✔ **OK** aaye toh panel theek mil raha hai.

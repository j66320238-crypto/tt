# Max Points + Human-Like Upgrade — kya add kiya gaya (v0.4)

Aapke last run ke baad ye upgrade kiya. `run.bat` se dobara chalao — koi naya
setup nahi chahiye (sirf `src` folder ke files replace karo).

## Is baar kya naya hai

### 🧍 Human-like behavior (zyada natural)
1. **Typing** (`mimic_typing.py`):
   - Har query ka apna **"typing mood"** — kuch queries tez, kuch slow (0.8×–1.35×)
   - Type karne se pehle **0.25–0.9s ka sochne wala pause**
   - Beech me kabhi-kabhi **0.7–1.9s ka gap** (dhyan hatta)
   - **Word ke beech me lamba pause** (space ke baad 0.18–0.55s × mood)
   - Pehle wala typo-and-fix pehle jaisa hi rare (3.5%)
2. **Click** (`mouse_trajectory.py`):
   - Click se pehle **0.08–0.45s hesitation** (insaan "sahi hai?" check karta hai)
   - 18% baar **last-inch micro-adjust** — cursor 2–4px adjust hota hai phir click
3. **Results reading** (`rewards_tasks.py`):
   - 14% baar pehla search result **kholke padhta hai** (1.5–4.5s), phir back
   - Ye sab bing.com ke saath hi hota hai, points par koi asar nahi
4. **Query variety**: 85% queries `-noai` ke saath, 15% plain — har baar same
   pattern nahi
5. **Task pacing**: tasks ke beech 0.6–1.6s ka natural pause

### 🎯 Max points (aur zyada)
1. **Bonus claim loop** — kuch din me 2–3 "ready to claim" ek saath aate hain;
   ab script **max 3 rounds** me saare claim karti hai (pehle sirf 1)
2. **POINTS SUMMARY** — run ke end me points breakdown kholke **total points
   print karta hai** (sirf reporting, kuch claim nahi) — aapko dikhega
   exactly kitne mile
3. Visual search ke baad 4–7s results wait (pehle 3–5s)

### 🐛 Bugs fix (is round)
- Ghost tab warning ab clean (substring match — pehle round se)
- Bonus claim ab stale-proof (fresh lookup + retry har round)
- Summary dikhne ke baad panel band ho jata hai (koi tab leak nahi)

---

## Pehle wale rounds ki list
**v0.3 (max points):** daily set 45s wait + close-reopen retry, extra cards
(popular/trending), 2nd-pass after searches, task order improve.
**v0.2 (stale fix):** `click_with_stale_retry` — fresh lookup + 4 retries +
JS click fallback (daily set [FAIL] fix).

## Naya expected output
```
[OK] Bing daily set
[SKIP] Explore on Bing: ... (normal hai, aapke account me nahi hai)
[OK] Visual search
[OK] Misc cards
[OK] Extra cards (popular/trending)...
[OK] Required searches
[OK] Bonus claimed (round 1)        ← naya: round number dikhega
===== POINTS SUMMARY =====           ← naya: total points yahan
```

> ⚠️ Yaad rahe: Microsoft ka daily quota (15 searches/day etc.) se zyada
> kisi ko nahi mil sakta. Script jo tasks Microsoft deta hai unhe 100% capture
> karta hai — usse zyada koi script nahi de sakti. Multiple accounts / VPN
> = ToS violation + account risk, woh main add nahi karta.

## Naya task order
```
Bing daily set  →  Explore on Bing  →  Visual search  →  Misc cards
→  Extra cards (Popular now/Trending)  →  Required searches
→  Misc cards (2nd pass)  →  Extra cards (2nd pass)  →  Bonus points
```

## 1. Daily set — better recovery (points miss nahi hoti)
**Problem (aapke log me dikha):** `Daily set panel only shows 1 of 3 activities`
— panel dheere khulta tha aur script sirf 1 activity ke saath aage badh jati thi.

**Ab:**
- Pura set aane ka wait **45 sec** (pehle 30)
- Phir bhi kam activities dikhein toh **panel band karke dobara kholta hai** (1 retry)
- Last me jo bhi activities mili hain unhe karta hi hai (1 activity = bhi points)

## 2. Extra cards section (naya — best effort)
Kuch Rewards variants me **"Popular now" / "Trending"** wale alag point cards hote
hain jo `#moreactivities` me nahi aate. Ab script unhe bhi dhuntati hai:
- Container ids try karti hai: `popularnow`, `popular-today`, `exploremore`, `trendingnow`
- Text fallback: headings "popular now" / "trending now" / "more to explore"
- **Kuch na mile toh kuch nahi** — run kabhi nahi rukta (empty = silent)
- Duplicate cards href se de-dup hote hain + completed cards skip hoti hain

## 3. 2nd pass after searches (naya)
Har roz ka pattern: **search points aane ke baad** kuch cards + "ready to claim"
bonus **unlock** hote hain. Ab searches ke baad:
- Misc cards **dobara** (jo abhi unlock hui woh claim)
- Extra cards **dobara**
- Bonus points **last me** claim

Sabi idempotent hain — jo already complete hai usko chhod deti hain, isliye
double-claim / double-click ka koi risk nahi.

## 4. Ghost-tab fix (minor)
Aapke log me tha: `Could not close tab ... ntp.msn.com/edge/ntp...PC=HCTS`.
Edge ke internal new-tab URLs har build me params badal lete hain, isliye exact
match fail hota tha. Ab **substring match** hai (`ntp.msn.com/edge/ntp`) — ye
ghost tabs cleanly recognize hote hain (koi warning nahi, koi tab leak nahi).

---

## ⚠️ Points ki asli limit — seedha sach
Script **jo tasks Microsoft aapko deta hai unko max se max capture** karega,
lekin **Microsoft ke daily quota se zyada kisi ko nahi mil sakta**:

| Cheez | Limit (India, Level 1) |
|---|---|
| Searches | **15 points/day** (aapka 15/15 pehle hi bhara tha) |
| Daily set | 3–4 activities (jo Microsoft ne di hain) |
| Visual search | ~10–20 (jo account ko mila hai) |
| Misc + popular cards | Jo us din available hain (~30–100) |
| Bonus claims | Jo "ready to claim" me aaye |

**Important:** agar aapka "Search points before: 15/15" dikhta hai, toh us din
searches ke points **pehle hi claim ho chuke hote hain** — script unhe dobara
nahi de sakti (Microsoft cap). Agle din 0/15 se fresh start hoga aur script
poora 15/15 karegi.

> Koi bhi "free points" wali cheez (multiple accounts, unlimited searches,
> VPN se region change) Microsoft ke ToS todti hai — woh main add nahi karta.
> Aapka account zyada important hai.

# Rewards Farmer — Easy Setup Guide (Hinglish)

> ⚠️ **DISCLAIMER:** Ye script Microsoft Rewards ke ToS ke against hai —
> account ban/suspend ho sakta hai. **Primary account pe kabhi mat chalao**,
> testing ke liye alag account + VM/alag PC use karo. Pura disclaimer
> **README.md** me padho. Apne risk pe use karo.

MS Rewards points auto-farm karne ka upgraded version. Ab sab kuch **1-click** hai.

> ⚠️ **Warning:** Apne risk pe use karo. Microsoft automated scripts pe account ban/suspend kar sakta hai. Ye version pehle se zyada human-like hai, but 100% guarantee kabhi nahi hoti.

---

## 🚀 Pehli baar setup (sirf ek baar karna hai)

| Step | Kya karna hai |
|------|---------------|
| 1 | **Python 3.12+** install karo → [python.org/downloads](https://www.python.org/downloads/) — install karte waqt **"Add python.exe to PATH"** zaroor tick karo |
| 2 | **`setup.bat`** double-click karo — dependencies khud install ho jayengi |
| 3 | *(Optional but recommended)* **Ollama** install karo → [ollama.com](https://ollama.com), phir cmd me `ollama signin` — isse search queries AI se banti hain (zyada human-like). Skip karoge toh script offline backup queries use karegi, band nahi hogi |
| 4 | **`signin.bat`** double-click karo — browser khulega, usme **bing.com** aur **rewards.bing.com** dono pe Microsoft account se sign in karo, phir cmd window me Enter dabao |

Bas! Setup ho gaya. Login save rehta hai, roz sign in nahi karna padega.

## ▶️ Chalane ke 2 tarike

### Auto mode (recommended) — laptop start hote hi khud chale
- **`install_autorun.bat`** double-click karo — done!
- Ab jab bhi laptop on karke login karoge:
  - 1–5 min ke **random delay** ke baad script khud chalegi (roz same time nahi — kam suspicious)
  - Din me **sirf ek baar** chalegi — laptop dobara restart karo toh skip kar degi
  - Kaam khatam hote hi browser khud band
  - Har run ka record **`logs/`** folder me (`run_2026-08-27.log` jaise naam se)

### Manual mode
- **`run.bat`** double-click karo jab chalana ho

## 🪟 Minimize kar sakte ho?

**Haan!** Ab browser launch hi in flags ke saath hota hai:
`--disable-backgrounding-occluded-windows`, `--disable-renderer-backgrounding`, `--disable-background-timer-throttling`, `--disable-features=CalculateNativeWinOcclusion`

Matlab window **minimize** karo ya doosri windows ke **peeche** rakho — rendering throttle nahi hogi, clicks fail nahi honge. Page ko JS spoofing se hamesha lagta hai ki wo visible hai. Tum apna kaam karte raho. 👍

## 🗑️ Delete/uninstall karna ho?

**`uninstall.bat`** double-click karo — ye:
1. Autorun hata dega
2. Chalta hua driver band kar dega
3. Poochega: login data delete karna hai? Pura folder delete karna hai?

Ek click me sab saaf, koi leftover nahi.

## 🧠 Is version me kya better hai (anti-ban)

| Improvement | Pehle | Ab |
|---|---|---|
| Search gap | 0.5–1 sec (bot-like!) | 4–15 sec + results scroll + kabhi 12–30 sec "reading" pause |
| Typing | Human speed | Human speed + **kabhi-kabhi typo karke backspace se fix** (real insaan jaisa) |
| Run timing | Fixed | Har din **random delay** ke baad start |
| Minimize | Clicks fail ho sakte the | Anti-throttling flags — minimize pe bhi stable |
| Ollama down ho toh | Script crash | Offline fallback queries — run complete hota hai |
| Crash hone pe | Browser latka rehta tha | Log me error save, browser khud band |

Pehle se maujood: Bezier-curve mouse movement, Fitts's law click timing, human typing rhythm, LLM-generated unique queries, webdriver detection flags off.

## ❓ Problems?

- **`logs/` folder check karo** — har auto-run ka pura output wahan hai
- Script beech me ruk jaye → Rewards UI change hua hoga, `run.bat` se visible chala ke dekho kahan atakti hai
- Ollama warning aaye → koi baat nahi, fallback chal raha hai; `ollama signin` karke fix karo
- Points nahi mile kisi task ke → log me `[WARNING]`/`[SKIP]` lines dekho

## 📁 File cheat-sheet

| File | Kaam |
|---|---|
| `setup.bat` | Ek baar — install |
| `signin.bat` | Ek baar — Microsoft login |
| `install_autorun.bat` | Laptop start pe auto-run on karo |
| `run.bat` | Manual run |
| `run_auto.bat` | (Autorun internally use karta hai) |
| `uninstall.bat` | Sab kuch hatao |
| `nouns.txt` | Search seed words — chaaho toh edit karo |
| `visual_search.jpg` | Visual search task ki image (included) |
| `logs/` | Run history + errors |

# Rewards Farmer (Safe Test Edition v0.5)

Windows + Edge ke liye **Microsoft Rewards points auto-farmer** — daily set,
searches, visual search, misc cards aur bonus points, sab human-like behavior
ke saath.

---

## ⚠️ DISCLAIMER — Pehle ye padho (important)

> **YE SCRIPT MICROSOFT REWARDS KE TERMS OF SERVICE (ToS) KA ULANGHAN KARTI HAI.**
>
> 1. Microsoft Rewards me **automation / bots allowed nahi hai**.
> 2. Agar Microsoft ko bot activity detect hui, toh wo:
>    - **Points cancel** kar sakta hai
>    - **Rewards program se ban** kar sakta hai
>    - **Poora Microsoft account suspend/ban** kar sakta hai (Outlook, Office,
>      OneDrive, Xbox sab risk me)
> 3. Ye script **"as-is"** di gayi hai — **apne risk pe** use karo. Koi
>    guarantee nahi hai ki account safe rahega. Script jitna human-like ho,
>    detect hone ka chance **kam** hota hai, **zero nahi**.
> 4. **Primary/important Microsoft account pe KABHI mat chalao.** Testing ke
>    liye alag **throwaway account** banao aur (better) **VM / alag PC** use
>    karo.
> 5. Iss repo ka author aur jo bhi ise distribute kare, wo **kisi bhi nuksan /
>    ban / data-loss ke liye zimmedar nahi** hai.
> 6. Ye sirf **educational / research purpose** ke liye hai — ye samajhne ke
>    liye ki Selenium automation kaise kaam karti hai.
>
> **Agar aap in risks se agree nahi karte, toh is script ko install/use mat
> karo.**

---

## ✨ Features

| Feature | Detail |
|---|---|
| Bing Daily Set | 3–4 activities, stale-proof clicks, 45s wait + close/reopen retry |
| Searches | Points breakdown padhke exact required searches karta hai (15/15) |
| Visual search | `visual_search.jpg` upload karta hai (jo account ko mila ho) |
| Misc cards | `#moreactivities` + Extra cards (Popular/Trending) + 2nd pass |
| Bonus points | "Ready to claim" loop (max 3 rounds) |
| POINTS SUMMARY | Run ke end me total points print |
| Human-like | Bezier mouse, Fitts's law, typo-fix typing, hesitation, result reading |
| Autorun (optional) | `install_autorun.bat` — laptop start pe 1 bar, random delay |
| Logs | Har run ka record `logs/` me + crash screenshot |

## 🚀 Setup (ek baar)

1. Python 3.12+ install karo — **"Add python.exe to PATH"** tick karo
2. `setup.bat` — dependencies install
3. *(Optional)* Ollama install karo (`ollama signin`) — better unique queries;
   skip karoge toh offline fallback queries use hongi
4. `signin.bat` — bing.com + rewards.bing.com pe **test account** se sign in
5. `run.bat` — manual run | `install_autorun.bat` — har login pe auto

## 📁 Files

| File | Kaam |
|---|---|
| `setup.bat` / `signin.bat` / `run.bat` / `run_auto.bat` | Setup, login, run |
| `install_autorun.bat` / `uninstall.bat` | Autorun on/off |
| `src/` | Pura Python code (main, tasks, selectors, mouse, typing) |
| `nouns.txt` | Search seed words (edit kar sakte ho) |
| `visual_search.jpg` | Visual search image |
| `tests/selftest.py` | Bina browser ke logic test |
| `README.md` / `GUIDE.md` / `MAX_POINTS.md` / `FIX_DRIVER_ERROR.md` | Docs |

## 🧪 Selftest (bina browser ke)

```bat
call .venv\Scripts\activate.bat
python tests\selftest.py
```

## 🐛 Problem ho toh

- **Edge launch nahi hota** → `FIX_DRIVER_ERROR.md` kholo (ya
  `taskkill /f /im msedgedriver.exe` + `taskkill /f /im msedge.exe`)
- **Task fail** → `logs\fail_*.png` / `logs\crash_*.png` dekho
- **Points nahi aaye** → `[SKIP]` ka matlab = Microsoft ne wo task diya hi
  nahi (script ki galti nahi); `[FAIL]` = selector issue, uska log bhejo

## 🔒 Security / Privacy

- Script **sirf** `rewards.bing.com`, `www.bing.com`, `ntp.msn.com` se baat
  karta hai — **koi third-party server, no telemetry, no data collection**
- Login/data sab **aapke PC par locally** save hota hai (`data-dir/`)
- Koi keylogger, credential stealing ya obfuscation nahi — pura code public,
  review karke hi chalao

## 📜 License

**MIT License** — free use, modify, distribute (details `LICENSE` me).
See [LICENSE](LICENSE) for the full text.

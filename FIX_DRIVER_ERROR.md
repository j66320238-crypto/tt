# Fix: "session not created: Chrome instance exited"

## Kya hua?
Edge browser **launch hone se pehle hi band** ho gaya. Ye tasks ka issue NAHI —
code sahi hai, par driver browser session bana hi nahi paya.

## Sabse common wajah (90%)
Pichhle run (jo crash/abort hua) ka **Edge ya msedgedriver process abhi bhi
background me chal raha hai** aur `data-dir` profile ko lock karke baitha hai.
Naaya Edge jab wahi profile kholne jata hai toh turant exit ho jata hai.

## Fix - CMD me ye chalao
```bat
taskkill /f /im msedgedriver.exe
taskkill /f /im msedge.exe
cd /d "E:\microsoft rewards faemer\rewards-farmer"
del data-dir\Singleton* /f /q
run.bat
```

> - `taskkill msedge.exe` saare Edge windows band karega — kaam save kar lena.
> - Login data DELETE nahI hota (sirf lock files `Singleton*` jaati hain).

## Agar phir bhi na chale
`check_edge.bat` double-click karo aur uska pura output bhejo. Ye batayega:

| Check | Kya batayega |
|---|---|
| Edge installed? | Registry me Edge entry |
| Edge version | Browser ka exact version |
| msedgedriver cache | Selenium Manager ka cached driver (mismatch yahan dikhta hai) |
| Chalu processes | Koi leftover msedge/msedgedriver (lock) |
| E: drive space | Disk full ho toh Edge profile nahi bana pata |
| Singleton files | Profile lock files |

## Extra cheezein jo issue de sakti hain
1. **Edge auto-update hua** (151.x) par cached msedgedriver purana:
   `%USERPROFILE%\.cache\selenium` folder delete karo → Selenium Manager fresh
   matching driver download karega (internet chahiye)
2. **Antivirus/Defender** ne msedgedriver block kiya ho → AV me folder exclusion
   daalo ya temporarily AV off karke test karo
3. **E: drive full** ho → space free karo
4. **Edge ka normal window manually open** tha usi profile pe → pehle band karo

## Shortcut test (bina pura run kiye)
```bat
python src\check_selectors.py
```
Ye bhi wahi driver launch karta hai — agar ye chal gaya, matlab driver theek
hai aur baat sirf purane process/lock ki thi.

# MTM testers
Run from the repo root (needs Python Playwright + Chrome). Results land in tools/testers/out/.
- `python3 tools/testers/kid.py 1500` — little kid: mashes the screen, flags errors, NaN stats, stuck menus, focus grabbers.
- `python3 tools/testers/speedrunner.py 10` — beelines through floors, probes skips (no key, elevator jumps).
- `python3 tools/testers/balance.py 1 1500` — upgrade audit (every paid upgrade must move a number) + one bot run per class.
- `python3 tools/testers/visual.py` — hides each on-screen character to prove it's drawn (zoom levels × floors), checks first-person floor glare, saves a contact sheet.
- `python3 tools/testers/fixes43.py` — regression checks for the v0.43 fix pass.
Set MTM_FILE=other.html to test another build.

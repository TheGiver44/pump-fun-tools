# pump-fun-tools

Tools, scripts, and experiments for trading and monitoring **pump.fun** tokens (mainly on Solana), built by GenoGrand (`@genogrand_eth`).

This repo is meant to be a practical toolbox, not a polished library: quick scripts you can run on a VPS or locally to watch new launches, do basic intel, and eventually wire into bots / overlays.

---

## Features (current & planned)

- **Dexscreener “latest pump tokens” watcher**
  - Polls Dexscreener’s `https://api.dexscreener.com/token-profiles/latest/v1` endpoint.
  - Filters for `chainId == "solana"` and pump.fun-style token addresses (ending in `pump`).
  - Prints clean “NEW TOKEN” blocks with:
    - Chain
    - Token address
    - Dexscreener link
    - Twitter/Telegram link (if present)
    - Description (if present, truncated)

- **Pump.fun / Solana monitoring (planned)**
  - Subscribe to trades or new launches for specific tokens or wallets.
  - Alert on volume / price thresholds.
  - Eventually plug into Telegram for push alerts.

- **Price / arbitrage tools (planned)**
  - Cross‑exchange price checks for BTC/SOL/XRP and potentially pump.fun coins (where data exists).
  - Basic spread / slippage calculations.

- **Research helpers (planned)**
  - Scripts to pull metadata, holders, and risk signals for tokens into markdown / JSON for later review.

---

## Requirements

- Python 3.10+ (tested with 3.10 / 3.11)
- `pip` for installing dependencies

Core Python deps (will likely expand as the repo grows):

```bash
pip install requests
```
If you use any async/WebSocket scripts, you’ll likely also need:

pip install websockets aiohttp
(See individual script headers once they’re added.)


Quick start: Dexscreener latest pump tokens watcher

This script polls Dexscreener’s “latest token profiles” feed and logs new Solana pump.fun‑style tokens.

1. Clone the repo

git clone https://github.com/TheGiver44/pump-fun-tools.git
cd pump-fun-tools
2. Install dependencies

pip install -r requirements.txt
# or, if you don't have one yet:
pip install requests
3. Run the watcher

Assuming the script lives at crypto/scripts/solana/dexscreener_latest_watcher.py:

python3 crypto/scripts/solana/dexscreener_latest_watcher.py
Example output:

[2026-03-27T09:40:01.123456] No new tokens this poll.
================================================================================
[2026-03-27T09:40:25.024303] NEW TOKEN
Chain: solana
Address: 5LTnCaan5TyDj32Gshg1kuACKKwVwU2gTxnfffUdpump
Dexscreener: https://dexscreener.com/solana/5ltncaan5tydj32gshg1kuackkwvwu2gtxnfffudpump
Twitter: https://x.com/i/communities/2037407155461017841
================================================================================
You can leave this running in tmux or screen on a VPS to watch fresh pump.fun launches.


Project structure (proposed)

As the repo grows, a structure like this keeps things sane:

pump-fun-tools/
  crypto/
    scripts/
      solana/
        dexscreener_latest_watcher.py
        pumpportal_new_tokens.py
        # other Solana/pump.fun scripts
      eth/
        # ETH / EVM scripts if needed
  docs/
    NOTES.md        # high-level notes, todos, design ideas
    ROADMAP.md      # what you want this toolkit to become
  requirements.txt
  README.md
Feel free to adapt this to how you actually lay things out; the key is keeping Solana / pump.fun specific logic under a predictable path (crypto/scripts/solana/).


Development notes


• No private keys: This repo is for monitoring, research, and helper scripts. Keep signing / private key material outside of it (env vars, secure key stores, or external wallets).
• APIs: When integrating with APIs (Dexscreener, PumpPortal, CEXes), store tokens/keys in environment variables, not in the code.
• Future direction:  • Wrap core scripts in small HTTP services so an agent (like OpenClaw) can orchestrate them via simple REST calls.
  • Add output formats that are easy to consume:    • JSON logs,
    • Markdown summaries for research,
    • Telegram‑ready messages.



Author

Built by GenoGrand (@genogrand_eth, GenoGrand.eth) as part of a broader set of crypto tools and automations.

• Twitter: https://twitter.com/genogrand_eth
• GitHub: https://github.com/TheGiver44 / https://github.com/SafuDev3000
• Link hub: https://linktr.ee/genogrand

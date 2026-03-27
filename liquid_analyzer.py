import asyncio
import aiohttp
from datetime import datetime, timedelta
from colorama import Fore, Style, init

# Initialize colorama for colored output
init(autoreset=True)

BASE_URL = "https://api.dexscreener.com/latest/dex"

async def fetch_pair_data(session, chain_id, pair_id):
    url = f"{BASE_URL}/pairs/{chain_id}/{pair_id}"
    async with session.get(url) as response:
        if response.status == 200:
            return await response.json()
        else:
            print(f"{Fore.RED}Error fetching data: {response.status}{Style.RESET_ALL}")
            return None

async def analyze_liquidity(chain_id, pair_id):
    async with aiohttp.ClientSession() as session:
        data = await fetch_pair_data(session, chain_id, pair_id)
        if not data or 'pair' not in data:
            print(f"{Fore.RED}No data found for the given pair.{Style.RESET_ALL}")
            return

        pair = data['pair']
        base_token = pair['baseToken']
        quote_token = pair['quoteToken']

        print(f"\n{Fore.BLUE}=== Liquidity Analysis for {base_token['symbol']}/{quote_token['symbol']} ==={Style.RESET_ALL}")
        print(f"Pair Address: {pair['pairAddress']}")
        print(f"Current Price: ${pair['priceUsd']}")

        # Current Liquidity
        current_liquidity = pair['liquidity']['usd']
        print(f"\n{Fore.CYAN}Current Liquidity:{Style.RESET_ALL} ${current_liquidity:,.2f}")

        # Historical Liquidity Analysis
        print(f"\n{Fore.CYAN}Liquidity Change Analysis:{Style.RESET_ALL}")
        time_frames = ['m5', 'h1', 'h6', 'h24']
        for tf in time_frames:
            if tf in pair['priceChange']:
                price_change = pair['priceChange'][tf]
                volume = pair['volume'][tf]
                estimated_previous_liquidity = current_liquidity / (1 + price_change / 100)
                liquidity_change = current_liquidity - estimated_previous_liquidity
                liquidity_change_percent = (liquidity_change / estimated_previous_liquidity) * 100

                print(f"\n{tf.upper()} Change:")
                print(f"  Estimated Previous Liquidity: ${estimated_previous_liquidity:,.2f}")
                print(f"  Liquidity Change: ${liquidity_change:,.2f} ({liquidity_change_percent:.2f}%)")
                print(f"  Volume: ${volume:,.2f}")

                if liquidity_change_percent < -5:
                    print(f"{Fore.RED}  Warning: Significant liquidity decrease in the last {tf}.{Style.RESET_ALL}")
                elif liquidity_change_percent > 5:
                    print(f"{Fore.GREEN}  Positive: Liquidity has increased in the last {tf}.{Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}  Stable: Liquidity has remained relatively stable in the last {tf}.{Style.RESET_ALL}")

        # Liquidity/Volume Ratio Analysis
        volume_24h = pair['volume']['h24']
        liquidity_volume_ratio = current_liquidity / volume_24h if volume_24h > 0 else float('inf')
        print(f"\n{Fore.CYAN}Liquidity to 24h Volume Ratio:{Style.RESET_ALL} {liquidity_volume_ratio:.2f}")
        if liquidity_volume_ratio < 0.5:
            print(f"{Fore.RED}Warning: Low liquidity compared to trading volume. Higher risk of price manipulation.{Style.RESET_ALL}")
        elif liquidity_volume_ratio > 2:
            print(f"{Fore.GREEN}Good: High liquidity compared to trading volume. Lower risk of price manipulation.{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}Moderate: Liquidity is proportional to trading volume.{Style.RESET_ALL}")

        # Final Assessment
        print(f"\n{Fore.BLUE}=== Liquidity Drain Assessment ==={Style.RESET_ALL}")
        if all(pair['priceChange'][tf] > -5 for tf in time_frames if tf in pair['priceChange']):
            print(f"{Fore.GREEN}Based on the available data, there's no clear indication of liquidity being drained.{Style.RESET_ALL}")
        elif any(pair['priceChange'][tf] < -10 for tf in time_frames if tf in pair['priceChange']):
            print(f"{Fore.RED}Warning: There are significant decreases in liquidity over some time frames. This could indicate potential liquidity draining or heavy selling pressure.{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}The liquidity shows some fluctuations. While not necessarily indicative of draining, it's advisable to monitor the situation closely.{Style.RESET_ALL}")

        print(f"\n{Fore.YELLOW}Note: This analysis is based on limited historical data. For a more comprehensive assessment, consider tracking liquidity over longer periods and consulting additional data sources.{Style.RESET_ALL}")

async def main():
    chain_id = input("Enter the chain ID (e.g., solana): ").strip()
    pair_id = input("Enter the pair ID: ").strip()
    await analyze_liquidity(chain_id, pair_id)

if __name__ == "__main__":
    asyncio.run(main())
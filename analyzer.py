import asyncio
import aiohttp
from datetime import datetime, timedelta
from colorama import Fore, Style, init

# Initialize colorama for colored output
init(autoreset=True)

BASE_URL = "https://api.dexscreener.com/latest/dex"
PUMP_FUN_URL = "https://frontend-api.pump.fun/coins"

async def fetch_pair_data(session, chain_id, pair_id):
    url = f"{BASE_URL}/pairs/{chain_id}/{pair_id}"
    async with session.get(url) as response:
        if response.status == 200:
            return await response.json()
        else:
            print(f"{Fore.RED}Error fetching data from DexScreener: {response.status}{Style.RESET_ALL}")
            return None

async def fetch_pump_fun_data(session, token_address):
    url = f"{PUMP_FUN_URL}/{token_address}"
    async with session.get(url) as response:
        if response.status == 200:
            return await response.json()
        else:
            print(f"{Fore.YELLOW}No data found on PUMP.FUN for this token.{Style.RESET_ALL}")
            return None

async def analyze_token(chain_id, pair_id):
    async with aiohttp.ClientSession() as session:
        data = await fetch_pair_data(session, chain_id, pair_id)
        if not data or 'pair' not in data:
            print(f"{Fore.RED}No data found for the given pair on DexScreener.{Style.RESET_ALL}")
            return

        pair = data['pair']
        base_token = pair['baseToken']
        quote_token = pair['quoteToken']

        print(f"\n{Fore.BLUE}=== Token Analysis for {base_token['symbol']} ==={Style.RESET_ALL}")
        print(f"Name: {base_token['name']}")
        print(f"Address: {base_token['address']}")
        print(f"Price: ${pair['priceUsd']}")

        # Fetch PUMP.FUN data
        pump_fun_data = await fetch_pump_fun_data(session, base_token['address'])
        if pump_fun_data:
            print(f"\n{Fore.MAGENTA}=== PUMP.FUN Data ==={Style.RESET_ALL}")
            print(f"Name: {pump_fun_data['name']}")
            print(f"Symbol: {pump_fun_data['symbol']}")
            print(f"Description: {pump_fun_data['description']}")
            print(f"Creator: {pump_fun_data['creator']}")
            print(f"Created: {datetime.fromtimestamp(pump_fun_data['created_timestamp']/1000)}")
            print(f"Total Supply: {pump_fun_data['total_supply']:,}")
            print(f"Market Cap: ${pump_fun_data['market_cap']:,.2f}")
            print(f"USD Market Cap: ${pump_fun_data['usd_market_cap']:,.2f}")
            
            if pump_fun_data['website']:
                print(f"Website: {pump_fun_data['website']}")
            if pump_fun_data['twitter']:
                print(f"Twitter: {pump_fun_data['twitter']}")
            if pump_fun_data['telegram']:
                print(f"Telegram: {pump_fun_data['telegram']}")
            
            print(f"Reply Count: {pump_fun_data['reply_count']}")
            print(f"NSFW: {'Yes' if pump_fun_data['nsfw'] else 'No'}")
            print(f"Currently Live: {'Yes' if pump_fun_data['is_currently_live'] else 'No'}")

        # Liquidity Analysis
        liquidity = pair['liquidity']['usd']
        print(f"\n{Fore.CYAN}Liquidity:{Style.RESET_ALL} ${liquidity:,.2f}")
        if liquidity < 10000:
            print(f"{Fore.RED}Warning: Low liquidity. Higher risk of price manipulation.{Style.RESET_ALL}")
        elif liquidity < 100000:
            print(f"{Fore.YELLOW}Caution: Moderate liquidity. Some price volatility risk.{Style.RESET_ALL}")
        else:
            print(f"{Fore.GREEN}Good: High liquidity. Lower risk of price manipulation.{Style.RESET_ALL}")

        # Volume Analysis
        volume_24h = pair['volume']['h24']
        print(f"\n{Fore.CYAN}24h Volume:{Style.RESET_ALL} ${volume_24h:,.2f}")
        if volume_24h > 1000000:
            print(f"{Fore.GREEN}Hot Token: High trading volume in the last 24 hours.{Style.RESET_ALL}")
        elif volume_24h > 100000:
            print(f"{Fore.YELLOW}Active Token: Moderate trading volume in the last 24 hours.{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}Low Volume: Limited trading activity in the last 24 hours.{Style.RESET_ALL}")

        # Transaction Analysis
        txns_24h = pair['txns']['h24']
        buy_sell_ratio = txns_24h['buys'] / (txns_24h['sells'] if txns_24h['sells'] > 0 else 1)
        print(f"\n{Fore.CYAN}24h Transactions:{Style.RESET_ALL} Buys: {txns_24h['buys']}, Sells: {txns_24h['sells']}")
        print(f"Buy/Sell Ratio: {buy_sell_ratio:.2f}")
        if buy_sell_ratio > 2:
            print(f"{Fore.GREEN}Bullish: More buys than sells in the last 24 hours.{Style.RESET_ALL}")
        elif buy_sell_ratio < 0.5:
            print(f"{Fore.RED}Bearish: More sells than buys in the last 24 hours.{Style.RESET_ALL}")

        # Age Analysis
        pair_age = datetime.now() - datetime.fromtimestamp(pair['pairCreatedAt'] / 1000)
        print(f"\n{Fore.CYAN}Pair Age:{Style.RESET_ALL} {pair_age.days} days")
        if pair_age < timedelta(days=7):
            print(f"{Fore.RED}Warning: New pair. Exercise caution.{Style.RESET_ALL}")
        elif pair_age < timedelta(days=30):
            print(f"{Fore.YELLOW}Caution: Relatively new pair. Monitor closely.{Style.RESET_ALL}")
        else:
            print(f"{Fore.GREEN}Established: Pair has been around for a while.{Style.RESET_ALL}")

        # Social Media Presence
        print(f"\n{Fore.CYAN}Social Media:{Style.RESET_ALL}")
        if 'socials' in pair['info']:
            for social in pair['info']['socials']:
                print(f"- {social['type'].capitalize()}: {social['url']}")
        else:
            print(f"{Fore.YELLOW}No social media information found on DexScreener.{Style.RESET_ALL}")

        # Website
        if 'websites' in pair['info'] and pair['info']['websites']:
            print(f"\n{Fore.CYAN}Website:{Style.RESET_ALL} {pair['info']['websites'][0]['url']}")
        else:
            print(f"\n{Fore.YELLOW}No website information found on DexScreener.{Style.RESET_ALL}")

        # Boost Status
        if 'boosts' in pair and 'active' in pair['boosts']:
            print(f"\n{Fore.CYAN}Boost Status:{Style.RESET_ALL} Active ({pair['boosts']['active']})")
        else:
            print(f"\n{Fore.YELLOW}No boost information found.{Style.RESET_ALL}")

        # Final Assessment
        print(f"\n{Fore.BLUE}=== Overall Assessment ==={Style.RESET_ALL}")
        if liquidity > 100000 and volume_24h > 100000 and buy_sell_ratio > 1 and pair_age > timedelta(days=30):
            print(f"{Fore.GREEN}This token appears to have good liquidity, volume, and longevity. Always do your own research before investing.{Style.RESET_ALL}")
        elif liquidity < 10000 or volume_24h < 10000 or buy_sell_ratio < 0.5 or pair_age < timedelta(days=7):
            print(f"{Fore.RED}This token shows some risk factors. Exercise extreme caution and thoroughly research before considering any investment.{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}This token shows mixed signals. Further research and caution are advised before making any investment decisions.{Style.RESET_ALL}")

async def main():
    chain_id = input("Enter the chain ID (e.g., solana): ").strip()
    pair_id = input("Enter the pair ID: ").strip()
    await analyze_token(chain_id, pair_id)

if __name__ == "__main__":
    asyncio.run(main())
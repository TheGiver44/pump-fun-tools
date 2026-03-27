import asyncio
import aiohttp
import logging
from colorama import Fore, Style, init


# Make sure to initialize colorama at the beginning of your script
init(autoreset=True)

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

MAX_RETRIES = 5
INITIAL_RETRY_DELAY = 1
MAX_RETRY_DELAY = 10
REQUEST_TIMEOUT = 15
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

async def get_pump_fun_data(mint_address: str):
    # Remove any potential '#' characters and extra spaces from the mint address
    clean_mint_address = mint_address.replace('#', '').strip()
    url = f"https://frontend-api.pump.fun/coins/{clean_mint_address}"
    
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
    delay = INITIAL_RETRY_DELAY
    async with aiohttp.ClientSession(timeout=timeout, headers=HEADERS) as session:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        logger.info(f"Pump.fun API response received for {clean_mint_address}")
                        return data
                    if response.status in (429, 500, 502, 503, 504, 530):
                        raise aiohttp.ClientResponseError(
                            response.request_info,
                            response.history,
                            status=response.status,
                            message="retryable status",
                            headers=response.headers,
                        )
                    logger.warning(f"Failed to fetch data. Status: {response.status}")
                    return None
            except aiohttp.ContentTypeError as e:
                logger.error(f"ContentTypeError: {e}. URL: {url}")
                return None
            except Exception as e:
                if attempt == MAX_RETRIES:
                    logger.error(f"Error fetching data from pump.fun: {e}")
                    return None
                logger.warning(f"Request failed (attempt {attempt}/{MAX_RETRIES}): {e}")
                await asyncio.sleep(delay)
                delay = min(delay * 2, MAX_RETRY_DELAY)

    logger.warning(f"No Pump.fun data found for {clean_mint_address}")
    return None

def format_pump_fun_data(data):
    if not data:
        return {f"{Fore.RED}Error{Style.RESET_ALL}": "No data available for this token."}

    formatted_data = {
        f"{Fore.CYAN}Token Info{Style.RESET_ALL}": {
            "Name": data.get('name', 'N/A'),
            "Symbol": data.get('symbol', 'N/A'),
            "Mint Address": data.get('mint', 'N/A'),
            "Total Supply": data.get('total_supply', 'N/A'),
        },
        f"{Fore.GREEN}Market Data{Style.RESET_ALL}": {
            "Market Cap": f"${data.get('market_cap', 'N/A')}",
            "USD Market Cap": f"${data.get('usd_market_cap', 'N/A')}",
            "Price": f"${data.get('price', 'N/A')}",
            "24h Volume": f"${data.get('volume_24h', 'N/A')}",
            "24h Price Change": f"{data.get('price_change_24h', 'N/A')}%",
        },
        f"{Fore.MAGENTA}Social Links{Style.RESET_ALL}": {
            "Website": data.get('website', 'N/A'),
            "Twitter": data.get('twitter', 'N/A'),
            "Telegram": data.get('telegram', 'N/A'),
        },
        f"{Fore.YELLOW}Token Safety{Style.RESET_ALL}": {
            "Has Website": f"{Fore.GREEN}Yes{Style.RESET_ALL}" if data.get('website') else f"{Fore.RED}No{Style.RESET_ALL}",
            "Has Social Media": f"{Fore.GREEN}Yes{Style.RESET_ALL}" if (data.get('twitter') or data.get('telegram')) else f"{Fore.RED}No{Style.RESET_ALL}",
        },
        f"{Fore.BLUE}Description{Style.RESET_ALL}": data.get('description', 'N/A'),
    }
    return formatted_data

def assess_token_safety(formatted_data):
    if not isinstance(formatted_data, dict):
        return 0, 0, [], f"{Fore.RED}Unable to assess token safety due to insufficient data.{Style.RESET_ALL}"

    safety_score = 0
    max_score = 7
    reasons = []

    token_safety = formatted_data.get(f"{Fore.YELLOW}Token Safety{Style.RESET_ALL}", {})
    market_data = formatted_data.get(f"{Fore.GREEN}Market Data{Style.RESET_ALL}", {})
    social_links = formatted_data.get(f"{Fore.MAGENTA}Social Links{Style.RESET_ALL}", {})
    token_info = formatted_data.get(f"{Fore.CYAN}Token Info{Style.RESET_ALL}", {})

    # Check for website
    if token_safety.get("Has Website") == f"{Fore.GREEN}Yes{Style.RESET_ALL}":
        safety_score += 1
        reasons.append(f"{Fore.GREEN}✓ Has a website{Style.RESET_ALL}")
    else:
        reasons.append(f"{Fore.RED}✗ No website{Style.RESET_ALL}")

    # Check for social media
    if token_safety.get("Has Social Media") == f"{Fore.GREEN}Yes{Style.RESET_ALL}":
        safety_score += 1
        reasons.append(f"{Fore.GREEN}✓ Has social media presence{Style.RESET_ALL}")
    else:
        reasons.append(f"{Fore.RED}✗ No social media presence{Style.RESET_ALL}")

    # Check market cap
    market_cap = market_data.get("USD Market Cap", "$N/A").replace("$", "").replace(",", "")
    if market_cap != "N/A" and float(market_cap) > 100000:
        safety_score += 1
        reasons.append(f"{Fore.GREEN}✓ Market cap over $100,000{Style.RESET_ALL}")
    else:
        reasons.append(f"{Fore.YELLOW}⚠ Low market cap or unavailable{Style.RESET_ALL}")

    # Check 24h volume
    volume = market_data.get("24h Volume", "$N/A").replace("$", "").replace(",", "")
    if volume != "N/A" and float(volume) > 10000:
        safety_score += 1
        reasons.append(f"{Fore.GREEN}✓ 24h volume over $10,000{Style.RESET_ALL}")
    else:
        reasons.append(f"{Fore.YELLOW}⚠ Low 24h volume or unavailable{Style.RESET_ALL}")

    # Check total supply
    total_supply = token_info.get("Total Supply", "N/A")
    if total_supply != "N/A":
        try:
            if int(total_supply) < 1000000000000:  # Less than 1 trillion
                safety_score += 1
                reasons.append(f"{Fore.GREEN}✓ Reasonable total supply{Style.RESET_ALL}")
            else:
                reasons.append(f"{Fore.YELLOW}⚠ High total supply{Style.RESET_ALL}")
        except ValueError:
            reasons.append(f"{Fore.YELLOW}⚠ Invalid total supply format{Style.RESET_ALL}")
    else:
        reasons.append(f"{Fore.YELLOW}⚠ Total supply unavailable{Style.RESET_ALL}")

    # Check for multiple social links
    social_count = sum(1 for link in social_links.values() if link != "N/A")
    if social_count >= 2:
        safety_score += 1
        reasons.append(f"{Fore.GREEN}✓ Multiple social media links{Style.RESET_ALL}")
    else:
        reasons.append(f"{Fore.YELLOW}⚠ Limited social media presence{Style.RESET_ALL}")

    # Check for price information
    if market_data.get("Price", "N/A") != "N/A":
        safety_score += 1
        reasons.append(f"{Fore.GREEN}✓ Price information available{Style.RESET_ALL}")
    else:
        reasons.append(f"{Fore.YELLOW}⚠ No price information{Style.RESET_ALL}")

    # Generate overall assessment
    if safety_score >= 6:
        overall = f"{Fore.GREEN}This token appears to have strong safety indicators.{Style.RESET_ALL}"
    elif safety_score >= 4:
        overall = f"{Fore.YELLOW}This token has some safety indicators, but exercise caution.{Style.RESET_ALL}"
    else:
        overall = f"{Fore.RED}This token has weak safety indicators. Exercise extreme caution.{Style.RESET_ALL}"

    return safety_score, max_score, reasons, overall

async def assess_token(mint_address):
    data = await get_pump_fun_data(mint_address)
    formatted_data = format_pump_fun_data(data)
    print(f"\nAssessment for token: {mint_address}")
    print_formatted_data(formatted_data)

    safety_score, max_score, reasons, overall = assess_token_safety(formatted_data)
    
    print(f"\n{Fore.CYAN}Safety Assessment:{Style.RESET_ALL}")
    for reason in reasons:
        print(f"  {reason}")
    
    print(f"\n{Fore.CYAN}Safety Score: {safety_score}/{max_score}{Style.RESET_ALL}")
    print(f"\n{Fore.CYAN}Overall Assessment:{Style.RESET_ALL}")
    print(overall)

def print_formatted_data(data, indent=0):
    if isinstance(data, dict):
        for key, value in data.items():
            print("  " * indent + f"{key}:")
            if isinstance(value, dict):
                print_formatted_data(value, indent + 1)
            else:
                print("  " * (indent + 1) + f"{value}")
        return
    print("  " * indent + f"{data}")

async def get_token_info(mint_address):
    data = await get_pump_fun_data(mint_address)
    if data:
        return {
            "name": data.get('name', 'N/A'),
            "symbol": data.get('symbol', 'N/A'),
            "market_cap_sol": data.get('market_cap', 'N/A'),
            "market_cap_usd": data.get('usd_market_cap', 'N/A'),
        }
    return None

async def main():
    while True:
        mint_address = input("\nEnter a Pump.fun token mint address (or 'q' to quit): ")
        if mint_address.lower() == 'q':
            break
        await assess_token(mint_address)

if __name__ == "__main__":
    asyncio.run(main())

import requests
import base58
from collections import defaultdict
import json
import time
import logging

# Initialize logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# RPC endpoints - we'll use multiple in case of rate limiting
RPC_URLS = [
    "https://mainnet.helius-rpc.com/?api-key=your_api_key_here",
    "https://api.mainnet-beta.solana.com"
]

headers = {
    "Content-Type": "application/json"
}

def get_token_accounts_paginated(token_mint_address, rpc_url, page_size=1000):
    holders = defaultdict(int)
    offset = 0
    
    while True:
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getTokenLargestAccounts",
            "params": [
                token_mint_address,
                {"commitment": "confirmed"}
            ]
        }

        try:
            response = requests.post(rpc_url, headers=headers, json=payload)
            response.raise_for_status()
            response_json = response.json()

            if "error" in response_json:
                error_message = response_json["error"].get("message", "Unknown error")
                logger.error(f"API error: {error_message}")
                raise ValueError(f"API request failed: {error_message}")

            accounts = response_json.get("result", {}).get("value", [])
            
            if not accounts:
                break

            for account in accounts:
                # Get detailed account info
                account_payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "getAccountInfo",
                    "params": [
                        account["address"],
                        {"encoding": "jsonParsed", "commitment": "confirmed"}
                    ]
                }

                account_response = requests.post(rpc_url, headers=headers, json=account_payload)
                account_response.raise_for_status()
                account_data = account_response.json()

                if "result" in account_data and account_data["result"].get("value"):
                    parsed_data = account_data["result"]["value"]["data"]["parsed"]["info"]
                    owner = parsed_data["owner"]
                    amount = int(parsed_data["tokenAmount"]["amount"])
                    
                    if amount > 0:
                        holders[owner] += amount

                # Add delay to avoid rate limiting
                time.sleep(0.1)

            if len(accounts) < page_size:
                break

            offset += page_size

        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {str(e)}")
            raise

    return holders

def get_token_holders(token_mint_address):
    for rpc_url in RPC_URLS:
        try:
            logger.info(f"Trying RPC endpoint: {rpc_url}")
            return get_token_accounts_paginated(token_mint_address, rpc_url)
        except Exception as e:
            logger.warning(f"Failed with RPC {rpc_url}: {str(e)}")
            continue
    
    raise ValueError("All RPC endpoints failed")

def format_token_amount(amount, decimals=9):
    """Format token amount with proper decimals"""
    return amount / (10 ** decimals)

def main():
    token_mint_address = input("Enter the token mint address: ")
    
    print(f"Fetching token holders for {token_mint_address}...")
    try:
        holders = get_token_holders(token_mint_address)

        print(f"\nFound {len(holders)} holders:")
        
        # Sort holders by amount
        sorted_holders = sorted(holders.items(), key=lambda x: x[1], reverse=True)
        
        # Print top holders with formatted amounts
        for owner, amount in sorted_holders:
            formatted_amount = format_token_amount(amount)
            print(f"Owner: {owner}")
            print(f"Amount: {formatted_amount:,.2f}")
            print("-" * 50)
        
        # Save results to a file
        filename = f"token_holders_{token_mint_address[:8]}.json"
        with open(filename, 'w') as f:
            json.dump({
                "token_mint": token_mint_address,
                "total_holders": len(holders),
                "holders": {
                    owner: format_token_amount(amount) 
                    for owner, amount in sorted_holders
                }
            }, f, indent=2)
        print(f"\nResults saved to {filename}")
    
    except ValueError as e:
        print(f"Error: {str(e)}")
    except Exception as e:
        print(f"An unexpected error occurred: {str(e)}")
        logger.exception("Detailed error information:")

if __name__ == "__main__":
    main()
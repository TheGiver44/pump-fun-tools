def calculate_accurate_price(token_info):
    virtual_sol_reserves = int(token_info['virtual_sol_reserves'])
    virtual_token_reserves = int(token_info['virtual_token_reserves'])
    total_supply = int(token_info['total_supply'])
    usd_market_cap = float(token_info['usd_market_cap'])
    market_cap_sol = float(token_info['market_cap'])

    # Calculate price in SOL
    price_in_sol = virtual_sol_reserves / virtual_token_reserves

    # Calculate SOL to USD rate
    sol_to_usd_rate = usd_market_cap / market_cap_sol

    # Calculate price in USD
    price_in_usd = price_in_sol * sol_to_usd_rate

    return {
        'price_in_sol': price_in_sol,
        'price_in_usd': price_in_usd,
        'sol_to_usd_rate': sol_to_usd_rate
    }

# Example usage
token_info = {
    "virtual_sol_reserves": "88031654213",
    "virtual_token_reserves": "365663943549456",
    "total_supply": "1000000000000000",
    "market_cap": "240.744694044",
    "usd_market_cap": "37332.27970540308"
}

price_info = calculate_accurate_price(token_info)
print(f"Price in SOL: {price_info['price_in_sol']:.9f}")
print(f"Price in USD: ${price_info['price_in_usd']:.9f}")
print(f"SOL to USD rate: ${price_info['sol_to_usd_rate']:.2f}")
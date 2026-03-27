def calculate_gains():
    print("\n=== Pump Token Gains Calculator ===\n")
    
    # Get inputs
    try:
        investment_usd = float(input("Enter investment amount in USD: $"))
        entry_mc = float(input("Enter entry market cap in USD: $"))
        target_mc = float(input("Enter target market cap in USD: $"))
        
        # Calculate multiplier and potential gains
        multiplier = target_mc / entry_mc
        potential_gain_usd = investment_usd * multiplier
        profit_usd = potential_gain_usd - investment_usd
        
        # Print results with formatting
        print("\n=== Results ===")
        print(f"Investment: ${investment_usd:,.2f}")
        print(f"Entry MC: ${entry_mc:,.2f}")
        print(f"Target MC: ${target_mc:,.2f}")
        print(f"Multiplier: {multiplier:.2f}x")
        print(f"Potential Value: ${potential_gain_usd:,.2f}")
        print(f"Profit: ${profit_usd:,.2f}")
        print(f"Percentage Gain: {((multiplier - 1) * 100):.2f}%")
        
    except ValueError:
        print("Please enter valid numbers!")
        return
    except ZeroDivisionError:
        print("Entry market cap cannot be zero!")
        return

if __name__ == "__main__":
    while True:
        calculate_gains()
        if input("\nCalculate again? (y/n): ").lower() != 'y':
            break
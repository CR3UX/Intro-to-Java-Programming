import numpy as np
import pandas as pd
import random

def simulate_bitcoin_price(days=60, initial_price=50000, volatility=0.05):
    """
    Simulate Bitcoin price data using a random walk model.
    """
    prices = [initial_price]
    for _ in range(days - 1):
        # Calculate daily return using a normal distribution
        # mean=0, std=volatility
        # Price(t) = Price(t-1) * (1 + return)
        daily_return = np.random.normal(0, volatility)
        new_price = prices[-1] * (1 + daily_return)
        prices.append(new_price)

    return prices

def calculate_moving_averages(prices_df):
    """
    Calculate 7-day and 30-day Moving Averages.
    """
    prices_df['MA7'] = prices_df['Price'].rolling(window=7).mean()
    prices_df['MA30'] = prices_df['Price'].rolling(window=30).mean()
    return prices_df

def golden_cross_strategy(prices_df):
    """
    Implement Golden Cross trading strategy.
    Buy when MA7 crosses above MA30.
    Sell when MA7 crosses below MA30.
    """
    ledger = []
    position = None # None, 'Long'
    cash = 10000 # Initial capital
    holdings = 0

    # We need at least 30 days of data for MA30
    for i in range(len(prices_df)):
        date = prices_df.index[i]
        price = prices_df['Price'].iloc[i]
        ma7 = prices_df['MA7'].iloc[i]
        ma30 = prices_df['MA30'].iloc[i]

        if pd.isna(ma7) or pd.isna(ma30):
            continue

        action = None

        # Check for Golden Cross (Buy Signal)
        # We need to check the previous day to confirm a cross, but for simplicity
        # we can just check the condition. If we want to be strict about "crossing",
        # we should check if MA7 > MA30 and MA7_prev <= MA30_prev.
        # Let's check previous day if possible.

        if i > 0:
            prev_ma7 = prices_df['MA7'].iloc[i-1]
            prev_ma30 = prices_df['MA30'].iloc[i-1]

            if not pd.isna(prev_ma7) and not pd.isna(prev_ma30):
                if prev_ma7 <= prev_ma30 and ma7 > ma30:
                    if position != 'Long':
                        # Buy
                        holdings = cash / price
                        cash = 0
                        position = 'Long'
                        action = 'Buy'
                        ledger.append({
                            'Day': i + 1,
                            'Price': price,
                            'Action': 'Buy',
                            'Holdings': holdings,
                            'Cash': cash,
                            'Portfolio Value': holdings * price
                        })

                elif prev_ma7 >= prev_ma30 and ma7 < ma30:
                    if position == 'Long':
                        # Sell
                        cash = holdings * price
                        holdings = 0
                        position = None
                        action = 'Sell'
                        ledger.append({
                            'Day': i + 1,
                            'Price': price,
                            'Action': 'Sell',
                            'Holdings': holdings,
                            'Cash': cash,
                            'Portfolio Value': cash
                        })

    return ledger, cash, holdings

def main():
    # Set seed for reproducibility
    np.random.seed(123)

    # Simulate 60 days of data
    # Note: To have 30-day MA for the last 30 days of the 60-day period,
    # we simulate 60 days. The first 29 days won't have MA30.
    prices = simulate_bitcoin_price(days=60, initial_price=30000, volatility=0.05)

    # Create DataFrame
    df = pd.DataFrame(prices, columns=['Price'])

    # Calculate MAs
    df = calculate_moving_averages(df)

    # Run Strategy
    ledger, final_cash, final_holdings = golden_cross_strategy(df)

    # Calculate final portfolio value
    final_price = df['Price'].iloc[-1]
    final_value = final_cash + (final_holdings * final_price)

    # Print Daily Ledger of Trades
    print("Daily Ledger of Trades:")
    print(f"{'Day':<5} | {'Price':<10} | {'Action':<6} | {'Holdings':<10} | {'Cash':<10} | {'Value':<10}")
    print("-" * 70)
    for trade in ledger:
        print(f"{trade['Day']:<5} | {trade['Price']:<10.2f} | {trade['Action']:<6} | {trade['Holdings']:<10.4f} | {trade['Cash']:<10.2f} | {trade['Portfolio Value']:<10.2f}")

    print("\n" + "="*30)
    print("Final Portfolio Performance")
    print("="*30)
    print(f"Initial Investment: $10000.00")
    print(f"Final Value:        ${final_value:.2f}")
    print(f"Return:             {((final_value - 10000) / 10000) * 100:.2f}%")

if __name__ == "__main__":
    main()

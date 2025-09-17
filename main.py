
import mysql.connector
import yfinance as yf


con = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Aarush@1408",
    database="trading_app"
)
cursor = con.cursor()

def insert_trade(ticker, trade_type, quantity, price):
    query = "INSERT INTO trades (ticker,trade_type, quantity, price) VALUES (%s, %s, %s, %s)"
    values = (ticker, trade_type, quantity, price)
    cursor.execute(query, values)
    con.commit()
    print("Trade inserted successfully.")
def get_trades():
    query = "SELECT * FROM trades"
    cursor.execute(query)
    trades = cursor.fetchall()
    return trades
insert_trade("META","BUY",5,779.90)
trades = get_trades()
for trade in trades:
    print(trade)
def get_live_price(ticker):
    stock = yf.Ticker(ticker)
    data = stock.history(period="1d")
    latest_price = data['Close'].iloc[-1]
    return latest_price

def find_duplicate_tesla_trades():
    """Find all Tesla trades and identify duplicates"""
    query = "SELECT * FROM trades WHERE ticker = 'AAPL'"
    cursor.execute(query)
    tesla_trades = cursor.fetchall()
    
    print(f"Found {len(tesla_trades)} Tesla trades:")
    for i, trade in enumerate(tesla_trades):
        print(f"{i+1}. {trade}")
    
    return tesla_trades

def remove_duplicate_tesla_trades():
    """Remove duplicate Tesla trades, keeping only the first occurrence of each unique combination"""
    # First, let's see what Tesla trades exist
    tesla_trades = find_duplicate_tesla_trades()
    
    if len(tesla_trades) <= 1:
        print("No duplicate Tesla trades found.")
        return
    
    # Create a set to track unique combinations (ticker, trade_type, quantity, price)
    seen_combinations = set()
    duplicates_to_remove = []
    
    for trade in tesla_trades:
        # Assuming the table structure is (id, ticker, trade_type, quantity, price)
        trade_key = (trade[1], trade[2], trade[3], trade[4])  # (ticker, trade_type, quantity, price)
        
        if trade_key in seen_combinations:
            duplicates_to_remove.append(trade[0])  # Add the ID to remove
        else:
            seen_combinations.add(trade_key)
    
    if duplicates_to_remove:
        print(f"\nFound {len(duplicates_to_remove)} duplicate Tesla trades to remove.")
        
        
        for trade_id in duplicates_to_remove:
            delete_query = "DELETE FROM trades WHERE id = %s"
            cursor.execute(delete_query, (trade_id,))
        
        con.commit()
        print(f"Successfully removed {len(duplicates_to_remove)} duplicate Tesla trades.")
        
        
        print("\nRemaining Tesla trades:")
        remaining_trades = find_duplicate_tesla_trades()
    else:
        print("No duplicate Tesla trades found.")

remove_duplicate_tesla_trades()

symbol = "AMZN"
price = get_live_price(symbol)
print(f"The latest price of {symbol} is {price}")
def reorder_trade_ids():
    """Reorder trade IDs to be sequential starting from 1"""
    # Get all trades ordered by current ID
    cursor.execute("SELECT * FROM trades ORDER BY id")
    trades = cursor.fetchall()
    
    print(f"Found {len(trades)} trades to reorder:")
    for trade in trades:
        print(f"ID {trade[0]}: {trade[1]} {trade[2]} {trade[3]} @ {trade[4]}")
    
    # Create a temporary table with new sequential IDs
    cursor.execute("""
        CREATE TEMPORARY TABLE temp_trades AS 
        SELECT ROW_NUMBER() OVER (ORDER BY id) as new_id, 
               ticker, trade_type, quantity, price, trade_date
        FROM trades 
        ORDER BY id
    """)
    
    # Clear the original table
    cursor.execute("DELETE FROM trades")
    
    # Insert data back with new sequential IDs
    cursor.execute("""
        INSERT INTO trades (id, ticker, trade_type, quantity, price, trade_date)
        SELECT new_id, ticker, trade_type, quantity, price, trade_date
        FROM temp_trades
    """)
    
    # Drop the temporary table
    cursor.execute("DROP TEMPORARY TABLE temp_trades")
    
    con.commit()
    
    print(f"\nSuccessfully reordered {len(trades)} trades with sequential IDs:")
    cursor.execute("SELECT * FROM trades ORDER BY id")
    reordered_trades = cursor.fetchall()
    for trade in reordered_trades:
        print(f"ID {trade[0]}: {trade[1]} {trade[2]} {trade[3]} @ {trade[4]}")

# Show current state
cursor.execute("SHOW TABLES")
tables = cursor.fetchall()
print("Tables in the database:")
for table in tables:
    print(table[0])

cursor.execute("SELECT * FROM trades")
trades = cursor.fetchall()
print("\nCurrent trades in the database:")
for trade in trades:
    print(trade)







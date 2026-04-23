## Binance Futures Testnet CLI

This project places USDT-M Futures orders on Binance Testnet from the command line.

### Features

- Supports `MARKET` and `LIMIT` orders
- Supports both `BUY` and `SELL`
- Validates CLI input before sending a request
- Prints a request summary, response details, and a success or failure message
- Logs API requests, responses, and errors to [`logs/app.log`](C:\Users\Nandani\Desktop\Binance%20FT\trading_bot\logs\app.log)

### Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Create a `.env` file in the project root with your Binance Futures Testnet credentials:

```env
API_KEY=your_testnet_key
API_SECRET=your_testnet_secret
```

### Usage

Market order:

```bash
python cli.py BTCUSDT BUY MARKET 0.001
```

Limit order:

```bash
python cli.py BTCUSDT SELL LIMIT 0.001 --price 65000
```

### Output

The CLI prints:

- Order request summary
- Order response details including `orderId`, `status`, `executedQty`, and `avgPrice` when available
- A final success or failure message

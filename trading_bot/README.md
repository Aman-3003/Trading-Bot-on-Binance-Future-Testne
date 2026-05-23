# Binance Futures Testnet Trading Bot

A small Python CLI application for placing `MARKET` and `LIMIT` orders on Binance USDT-M Futures Testnet.

## Features

- Places Binance Futures Testnet orders through signed REST API calls using the Python standard library
- Supports `BUY` and `SELL`
- Supports `MARKET` and `LIMIT`
- Validates CLI input before sending requests
- Separates API client, order logic, validation, logging, and CLI layers
- Logs API requests, responses, and errors to `logs/trading_bot.log`

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
  cli.py
  README.md
  requirements.txt
```

## Setup

1. Create and activate a virtual environment.

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies. The project currently has no third-party dependencies, but this keeps the setup consistent.

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root. You can also export these variables in your shell instead.

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

Use credentials from Binance Futures Testnet. All requests default to:

```text
https://testnet.binancefuture.com
```

## Run Examples

Place a market buy order:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Place a limit sell order:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```

## CLI Arguments

| Argument | Required | Example | Notes |
| --- | --- | --- | --- |
| `--symbol` | Yes | `BTCUSDT` | USDT-M pair |
| `--side` | Yes | `BUY` | `BUY` or `SELL` |
| `--type` | Yes | `MARKET` | `MARKET` or `LIMIT` |
| `--quantity` | Yes | `0.001` | Must be greater than zero |
| `--price` | For limit orders | `70000` | Must be greater than zero |
| `--base-url` | No | `https://testnet.binancefuture.com` | Override only for testing |

## Output

The app prints:

- Order request summary
- Order response details: `orderId`, `status`, `executedQty`, `avgPrice`
- Success or failure message

## Logging

Logs are written to:

```text
logs/trading_bot.log
```

The log includes signed API request metadata with the signature redacted, raw Binance response body, and network/API errors.

To produce the required sample logs, run at least one market order and one limit order using your testnet credentials. Keep `logs/trading_bot.log` with your submission.

## Assumptions

- This project targets Binance USDT-M Futures Testnet only.
- `LIMIT` orders use `timeInForce=GTC`.
- API keys are loaded from environment variables or `.env`.
- The bot does not manage leverage, margin mode, or account balances.

"""Binance client wrapper for Futures Testnet access."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from binance.client import Client
from dotenv import load_dotenv


class BinanceClient:
    """Create and expose a configured Binance Futures Testnet client."""

    def __init__(self) -> None:
    """Initialize the Binance client from environment variables."""
    from pathlib import Path
    from dotenv import load_dotenv
    import os
    import logging

    # Path to .env file
    env_path = Path(__file__).resolve().parents[1] / ".env"

    # Load .env file
    load_dotenv(dotenv_path=env_path)

    print("ENV PATH:", env_path)
    print("FILE EXISTS:", env_path.exists())
    print("API KEY:", os.getenv("API_KEY"))
    print("API SECRET:", os.getenv("API_SECRET"))

    self._logger = logging.getLogger(__name__)

    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_SECRET")

    if not api_key or not api_secret:
        self._logger.error("Missing Binance API credentials in environment")
        raise ValueError("Missing API_KEY or API_SECRET in .env file")

    self._client = Client(api_key, api_secret, testnet=True)
    self._logger.info("Binance Futures Testnet client initialized")

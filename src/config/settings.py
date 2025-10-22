"""Configuration management for the trading bot"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration manager for the trading bot"""

    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize configuration

        Args:
            config_path: Path to the YAML configuration file
        """
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self._validate_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if not self.config_path.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_path}\n"
                f"Please copy config.example.yaml to config.yaml and configure it."
            )

        with open(self.config_path, 'r') as f:
            config = yaml.safe_load(f)

        # Override with environment variables where applicable
        self._load_env_variables(config)

        return config

    def _load_env_variables(self, config: Dict[str, Any]):
        """Override config values with environment variables for security"""

        # Robinhood
        if os.getenv('ROBINHOOD_USERNAME'):
            config['broker']['credentials']['robinhood']['username'] = os.getenv('ROBINHOOD_USERNAME')
        if os.getenv('ROBINHOOD_PASSWORD'):
            config['broker']['credentials']['robinhood']['password'] = os.getenv('ROBINHOOD_PASSWORD')

        # Schwab
        if os.getenv('SCHWAB_API_KEY'):
            config['broker']['credentials']['schwab']['api_key'] = os.getenv('SCHWAB_API_KEY')
        if os.getenv('SCHWAB_API_SECRET'):
            config['broker']['credentials']['schwab']['api_secret'] = os.getenv('SCHWAB_API_SECRET')

        # Alpaca
        if os.getenv('ALPACA_API_KEY'):
            config['broker']['credentials']['alpaca']['api_key'] = os.getenv('ALPACA_API_KEY')
        if os.getenv('ALPACA_API_SECRET'):
            config['broker']['credentials']['alpaca']['api_secret'] = os.getenv('ALPACA_API_SECRET')

        # Email
        if os.getenv('SMTP_USERNAME'):
            config['notifications']['email']['smtp_username'] = os.getenv('SMTP_USERNAME')
        if os.getenv('SMTP_PASSWORD'):
            config['notifications']['email']['smtp_password'] = os.getenv('SMTP_PASSWORD')

        # SMS/Twilio
        if os.getenv('TWILIO_ACCOUNT_SID'):
            config['notifications']['sms']['twilio_account_sid'] = os.getenv('TWILIO_ACCOUNT_SID')
        if os.getenv('TWILIO_AUTH_TOKEN'):
            config['notifications']['sms']['twilio_auth_token'] = os.getenv('TWILIO_AUTH_TOKEN')

    def _validate_config(self):
        """Validate configuration values"""
        required_keys = ['strategy', 'broker', 'safety', 'market', 'monitoring']

        for key in required_keys:
            if key not in self.config:
                raise ValueError(f"Missing required configuration section: {key}")

        # Validate strategy
        strategy = self.config['strategy']
        if not strategy.get('ticker'):
            raise ValueError("Ticker symbol is required in strategy configuration")

        if strategy.get('entry_drop_percent', 0) <= 0:
            raise ValueError("entry_drop_percent must be positive")

        if strategy.get('exit_profit_percent', 0) <= 0:
            raise ValueError("exit_profit_percent must be positive")

        # Validate safety settings
        if not self.config['safety'].get('paper_trading', True):
            print("\n" + "="*60)
            print("WARNING: PAPER TRADING IS DISABLED!")
            print("You are about to trade with REAL MONEY!")
            print("="*60 + "\n")

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-notation key

        Args:
            key: Configuration key (e.g., 'strategy.ticker')
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value

    @property
    def ticker(self) -> str:
        """Get the ticker symbol"""
        return self.get('strategy.ticker')

    @property
    def entry_drop_percent(self) -> float:
        """Get the entry drop percentage"""
        return self.get('strategy.entry_drop_percent')

    @property
    def exit_profit_percent(self) -> float:
        """Get the exit profit percentage"""
        return self.get('strategy.exit_profit_percent')

    @property
    def shares_per_trade(self) -> int:
        """Get shares per trade"""
        return self.get('strategy.shares_per_trade')

    @property
    def max_positions(self) -> int:
        """Get maximum concurrent positions"""
        return self.get('strategy.max_positions')

    @property
    def paper_trading(self) -> bool:
        """Check if paper trading is enabled"""
        return self.get('safety.paper_trading', True)

    @property
    def primary_broker(self) -> str:
        """Get primary broker name"""
        return self.get('broker.primary')

    @property
    def max_daily_loss(self) -> float:
        """Get maximum daily loss limit"""
        return self.get('safety.max_daily_loss', float('inf'))

    @property
    def check_interval(self) -> int:
        """Get price check interval in seconds"""
        return self.get('monitoring.check_interval_seconds', 10)


# Global configuration instance
_config = None


def get_config(config_path: str = "config.yaml") -> Config:
    """
    Get or create global configuration instance

    Args:
        config_path: Path to configuration file

    Returns:
        Config instance
    """
    global _config
    if _config is None:
        _config = Config(config_path)
    return _config

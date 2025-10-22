"""Notification system for trading events"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class NotificationManager:
    """Manage email and SMS notifications"""

    def __init__(self, config: Dict):
        """
        Initialize notification manager

        Args:
            config: Notification configuration dictionary
        """
        self.config = config
        self.email_enabled = config.get('email', {}).get('enabled', False)
        self.sms_enabled = config.get('sms', {}).get('enabled', False)

    def send_email(self, subject: str, message: str):
        """
        Send email notification

        Args:
            subject: Email subject
            message: Email body
        """
        if not self.email_enabled:
            return

        try:
            email_config = self.config['email']
            smtp_server = email_config.get('smtp_server')
            smtp_port = email_config.get('smtp_port')
            username = email_config.get('smtp_username')
            password = email_config.get('smtp_password')
            recipients = email_config.get('recipients', [])

            if not all([smtp_server, username, password, recipients]):
                logger.warning("Email configuration incomplete")
                return

            # Create message
            msg = MIMEMultipart()
            msg['From'] = username
            msg['To'] = ', '.join(recipients)
            msg['Subject'] = f"[TQQQ Bot] {subject}"

            msg.attach(MIMEText(message, 'plain'))

            # Send email
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(username, password)
                server.send_message(msg)

            logger.debug(f"Email sent: {subject}")

        except Exception as e:
            logger.error(f"Error sending email: {e}")

    def send_sms(self, message: str):
        """
        Send SMS notification via Twilio

        Args:
            message: SMS message body
        """
        if not self.sms_enabled:
            return

        try:
            from twilio.rest import Client

            sms_config = self.config['sms']
            account_sid = sms_config.get('twilio_account_sid')
            auth_token = sms_config.get('twilio_auth_token')
            from_number = sms_config.get('twilio_phone_number')
            to_number = sms_config.get('recipient_phone_number')

            if not all([account_sid, auth_token, from_number, to_number]):
                logger.warning("SMS configuration incomplete")
                return

            client = Client(account_sid, auth_token)
            client.messages.create(
                body=f"[TQQQ Bot] {message}",
                from_=from_number,
                to=to_number
            )

            logger.debug("SMS sent")

        except ImportError:
            logger.error("Twilio package not installed. Install: pip install twilio")
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")

    def notify_trade(self, action: str, ticker: str, shares: int, price: float):
        """
        Notify about trade execution

        Args:
            action: 'buy' or 'sell'
            ticker: Stock ticker
            shares: Number of shares
            price: Execution price
        """
        subject = f"{action.upper()} Trade Executed"
        message = (
            f"{action.upper()}: {shares} shares of {ticker} at ${price:.2f}\n"
            f"Total: ${shares * price:.2f}"
        )

        self.send_email(subject, message)

        if self.config.get('sms', {}).get('notify_on_trade', False):
            self.send_sms(f"{action.upper()} {shares} {ticker} @ ${price:.2f}")

    def notify_error(self, error_message: str):
        """
        Notify about errors

        Args:
            error_message: Error description
        """
        subject = "Error Alert"
        self.send_email(subject, error_message)

        if self.config.get('sms', {}).get('notify_on_error', False):
            self.send_sms(f"ERROR: {error_message}")

    def notify_daily_summary(self, summary: Dict):
        """
        Send daily trading summary

        Args:
            summary: Dictionary with daily statistics
        """
        subject = "Daily Trading Summary"
        message = (
            f"Trading Summary\n"
            f"{'='*40}\n"
            f"Total Trades: {summary.get('total_trades', 0)}\n"
            f"Winning Trades: {summary.get('wins', 0)}\n"
            f"Losing Trades: {summary.get('losses', 0)}\n"
            f"Win Rate: {summary.get('win_rate', 0):.2f}%\n"
            f"Total P&L: ${summary.get('total_pnl', 0):.2f}\n"
            f"Open Positions: {summary.get('open_positions', 0)}\n"
        )

        self.send_email(subject, message)

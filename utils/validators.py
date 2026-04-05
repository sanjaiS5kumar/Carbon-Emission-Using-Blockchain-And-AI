"""
Validators for input data
"""


def validate_emission_data(emission_value):
    """
    Validate emission data

    Args:
        emission_value: Carbon emission value to validate

    Returns:
        Boolean indicating if valid
    """
    try:
        emission = float(emission_value)
        return emission >= 0  # Must be non-negative
    except (ValueError, TypeError):
        return False


def validate_wallet_address(address):
    """
    Validate Ethereum wallet address

    Args:
        address: Wallet address string

    Returns:
        Boolean indicating if valid
    """
    if not address or not isinstance(address, str):
        return False

    # Basic Ethereum address validation
    # Must start with 0x and be 42 characters long
    if not address.startswith('0x'):
        return False

    if len(address) != 42:
        return False

    # Check if hexadecimal
    try:
        int(address[2:], 16)
        return True
    except ValueError:
        return False


def validate_timeframe(timeframe):
    """
    Validate prediction timeframe

    Args:
        timeframe: Number of months for prediction

    Returns:
        Boolean indicating if valid
    """
    try:
        months = int(timeframe)
        return 1 <= months <= 60  # Between 1 and 60 months (5 years)
    except (ValueError, TypeError):
        return False


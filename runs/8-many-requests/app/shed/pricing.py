"""What a member pays up front."""


def deposit(tool, member, config):
    """Cents to leave at the desk. They come back with the tool."""
    if member["category"] == "plus":
        return 0
    amount = tool["price"] * config["deposit"]["share"] // 100
    return amount

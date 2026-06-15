"""Sample app module"""

def greet(name: str) -> str:
    """Return greeting for name."""
    return f"Hello, {name}!"


class Greeter:
    """Simple greeter class"""
    def __init__(self, prefix: str = "Hello"):
        self.prefix = prefix

    def greet(self, name: str):
        """Greet by name."""
        return f"{self.prefix}, {name}"

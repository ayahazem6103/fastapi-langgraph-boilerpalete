import string
import random
from typing import Any
from helpers.config import get_settings, Settings

class BaseService:
    """
    Base class for services.
    """

    def __init__(self):
        self.settings: Settings = get_settings()
       
            
    def generate_random_key(self, base=16) -> str:
        chars = string.ascii_letters+string.digits
        return ''.join(random.choice(chars) for _ in range(base))
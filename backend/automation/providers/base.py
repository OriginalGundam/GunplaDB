from abc import ABC, abstractmethod
from typing import List
from automation.models import RetailerListing


class RetailerProvider(ABC):

    @abstractmethod
    def collect(self) -> List[RetailerListing]:
        raise NotImplementedError

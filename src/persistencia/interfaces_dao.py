from abc import ABC, abstractmethod


class IBaseDAO(ABC):
    @abstractmethod
    def get_all(self):
        raise NotImplementedError

    @abstractmethod
    def count(self):
        raise NotImplementedError

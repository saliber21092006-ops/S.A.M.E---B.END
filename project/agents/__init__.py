from abc import ABC, abstractmethod

class BaseLLM(ABC):
    @abstractmethod
    def generate(self, messages):
        """Generate a complete response"""
        pass

    @abstractmethod
    def stream_generate(self, messages):
        """Generate a response and yield chunks progressively"""
        pass
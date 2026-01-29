"""
LLM Provider Interface and Implementations
Unified interface for different LLM backends
"""

from typing import Optional, Dict, Any
from abc import ABC, abstractmethod
import os
from enum import Enum


class LLMProviderType(str, Enum):
    """Supported LLM providers"""
    OPENAI = "openai"
    GROQ = "groq"
    GEMINI = "gemini"
    GOOGLE = "google"


class LLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """Generate text from prompt"""
        pass
    
    @abstractmethod
    def validate_api_key(self) -> bool:
        """Validate that API key is properly configured"""
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI API provider"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not configured")
        
        try:
            import openai
            openai.api_key = self.api_key
            self.client = openai.OpenAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("openai package not installed")
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        model: str = "gpt-4",
        **kwargs
    ) -> str:
        """Generate text using OpenAI API"""
        
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def validate_api_key(self) -> bool:
        """Validate API key"""
        try:
            self.client.models.list()
            return True
        except:
            return False


class GroqProvider(LLMProvider):
    """Groq API provider"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("Groq API key not configured")
        
        try:
            from groq import Groq
            self.client = Groq(api_key=self.api_key)
        except ImportError:
            raise ImportError("groq package not installed")
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        model: str = "llama-3.1-70b-versatile",
        **kwargs
    ) -> str:
        """Generate text using Groq API"""
        
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"Groq API error: {str(e)}")
    
    def validate_api_key(self) -> bool:
        """Validate API key"""
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-70b-versatile",
                messages=[{"role": "user", "content": "test"}],
                max_tokens=1
            )
            return True
        except:
            return False


class GeminiProvider(LLMProvider):
    """Google Gemini API provider"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("Gemini API key not configured")
        
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self.client = genai
        except ImportError:
            raise ImportError("google-generativeai package not installed")
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        model: str = "gemini-2.5-pro",
        **kwargs
    ) -> str:
        """Generate text using Gemini API"""
        
        try:
            generation_config = {
                "temperature": temperature,
                "max_output_tokens": max_tokens,
                **kwargs
            }
            
            model_instance = self.client.GenerativeModel(
                model,
                generation_config=generation_config
            )
            
            response = model_instance.generate_content(prompt)
            
            return response.text
            
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")
    
    def validate_api_key(self) -> bool:
        """Validate API key"""
        try:
            model = self.client.GenerativeModel("gemini-2.5-pro")
            response = model.generate_content("test", stream=False)
            return True
        except:
            return False


class LLMProviderFactory:
    """Factory for creating LLM providers"""
    
    _providers = {
        LLMProviderType.OPENAI: OpenAIProvider,
        LLMProviderType.GROQ: GroqProvider,
        LLMProviderType.GEMINI: GeminiProvider,
    }
    
    @classmethod
    def create(
        cls,
        provider_type: str,
        api_key: Optional[str] = None
    ) -> LLMProvider:
        """Create an LLM provider instance"""
        
        try:
            provider_class = cls._providers[provider_type]
            return provider_class(api_key)
        except KeyError:
            raise ValueError(f"Unknown provider type: {provider_type}")
    
    @classmethod
    def create_from_config(cls, config) -> LLMProvider:
        """Create provider from config object"""
        
        # Try providers in order of preference
        if config.openai_api_key:
            return cls.create(LLMProviderType.OPENAI, config.openai_api_key)
        elif config.groq_api_key:
            return cls.create(LLMProviderType.GROQ, config.groq_api_key)
        elif config.gemini_api_key:
            return cls.create(LLMProviderType.GEMINI, config.gemini_api_key)
        else:
            raise ValueError("No LLM API key configured")
    
    @classmethod
    def get_available_providers(cls) -> list:
        """Get list of available provider types"""
        return list(cls._providers.keys())


class EmbeddingProvider:
    """Interface for embedding providers"""
    
    @staticmethod
    def create_embeddings(
        texts: list,
        model: str = "text-embedding-3-small"
    ) -> list:
        """Create embeddings from texts"""
        
        try:
            from langchain_google_genai import GoogleGenerativeAIEmbeddings
            
            embeddings = GoogleGenerativeAIEmbeddings(
                model=model,
                google_api_key=os.getenv("GOOGLE_API_KEY")
            )
            
            return embeddings.embed_documents(texts)
            
        except Exception as e:
            print(f"Error creating embeddings: {str(e)}")
            return []

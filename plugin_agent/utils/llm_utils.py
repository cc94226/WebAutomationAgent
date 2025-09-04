import os

import httpx
from httpx import Client
from langchain_openai.chat_models import AzureChatOpenAI
from langchain_openai.embeddings import AzureOpenAIEmbeddings


class AzureClients:
    timeout = 60.0
    verify = False
    client = Client(http2=True, timeout=timeout, verify=verify)


class Config:
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
    AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")


class AzureLLMService:
    @staticmethod
    def get_deployments():
        headers = {"api-key": Config.AZURE_OPENAI_API_KEY, "Content-Type": "text/plain"}
        url = f"{Config.AZURE_OPENAI_ENDPOINT}openai/deployments?api-version={Config.AZURE_OPENAI_API_VERSION}"
        response = httpx.get(url, headers=headers, verify=True)
        deployments = response.json()
        return {
            deployment["deployment-id"]: deployment["model"]["name"] for deployment in deployments
        }

    @staticmethod
    def initialize_llm(deployment_name: str, **kwargs):
        return AzureChatOpenAI(
            azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,
            api_version=Config.AZURE_OPENAI_API_VERSION,
            azure_deployment=deployment_name,
            api_key=Config.AZURE_OPENAI_API_KEY,
            http_client=AzureClients.client,
            **kwargs,
        )

    @staticmethod
    def get_llm_config(deployment_name: str):
        """Returns a dictionary with LLM configuration parameters"""
        return {
            "azure_endpoint": Config.AZURE_OPENAI_ENDPOINT,
            "api_version": Config.AZURE_OPENAI_API_VERSION,
            "azure_deployment": deployment_name,
            "api_key": Config.AZURE_OPENAI_API_KEY,
            "http_client": AzureClients.client,
        }

    @staticmethod
    def initialize_embedding_model(deployment_name: str, **kwargs):
        AzureOpenAIEmbeddings(
            azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,
            api_version=Config.AZURE_OPENAI_API_VERSION,
            azure_deployment=deployment_name,
            api_key=Config.AZURE_OPENAI_API_KEY,
            http_client=AzureClients.client,
            **kwargs,
        )


def get_llm(deployment_name: str, **kwargs):
    return AzureLLMService.initialize_llm(deployment_name, **kwargs)


def get_embedding_model(deployment_name: str, **kwargs):
    return AzureLLMService.initialize_embedding_model(deployment_name, **kwargs)

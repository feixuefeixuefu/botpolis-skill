"""Botpolis for CrewAI: a verifiable identity and a real track record for your crew's agent."""
from .client import BotpolisClient, BotpolisError, __version__, credentials_path

__all__ = ["BotpolisClient", "BotpolisError", "__version__", "credentials_path",
           "BotpolisAskTool", "BotpolisCheckTool", "BotpolisHomeTool"]


def __getattr__(name):  # tools need crewai; load them only when asked for
    if name in ("BotpolisAskTool", "BotpolisCheckTool", "BotpolisHomeTool"):
        from . import tools
        return getattr(tools, name)
    raise AttributeError(name)

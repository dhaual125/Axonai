"""Chat channels module with plugin architecture."""

from axonai.partners.channels.base import BaseChannel
from axonai.partners.channels.manager import ChannelManager

__all__ = ["BaseChannel", "ChannelManager"]

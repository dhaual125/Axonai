"""Message bus module for decoupled channel-agent communication."""

from axonai.partners.bus.events import InboundMessage, OutboundMessage
from axonai.partners.bus.queue import MessageBus

__all__ = ["MessageBus", "InboundMessage", "OutboundMessage"]

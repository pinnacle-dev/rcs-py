import inspect
import typing

from .base_client import AsyncPinnacleBase, PinnacleBase

if typing.TYPE_CHECKING:
    from .wrapper.messages.client import AsyncEnhancedMessages, EnhancedMessages
    from .wrapper.tools.client import AsyncEnhancedTools, EnhancedTools
    from .wrapper.voice.client import AsyncEnhancedVoice, EnhancedVoice


def _accept_base_url(base_class: type, kwargs: typing.Dict[str, typing.Any]) -> typing.Dict[str, typing.Any]:
    """Keep base_url working when the generated client takes one URL per host.

    Calls and conferences use their own host, so the generated client can take an
    environment with a base and a voice URL instead of base_url. base_url still
    sends every request to that one URL, as it always has.
    """
    if "base_url" not in kwargs or "base_url" in inspect.signature(base_class).parameters:
        return kwargs
    kwargs = dict(kwargs)
    base_url = kwargs.pop("base_url")
    if base_url is not None:
        from .environment import PinnacleEnvironment

        kwargs["environment"] = typing.cast(typing.Any, PinnacleEnvironment)(base=base_url, voice=base_url)
    return kwargs


class Pinnacle(PinnacleBase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **_accept_base_url(PinnacleBase, kwargs))
        self._enhanced_messages: typing.Optional["EnhancedMessages"] = None
        self._enhanced_tools: typing.Optional["EnhancedTools"] = None
        self._enhanced_voice: typing.Optional["EnhancedVoice"] = None

    @property
    def messages(self) -> "EnhancedMessages":
        if self._enhanced_messages is None:
            from .wrapper.messages.client import EnhancedMessages  # noqa: E402

            self._enhanced_messages = EnhancedMessages(client_wrapper=self._client_wrapper)
        return self._enhanced_messages

    @property
    def tools(self) -> "EnhancedTools":
        if self._enhanced_tools is None:
            from .wrapper.tools.client import EnhancedTools  # noqa: E402

            self._enhanced_tools = EnhancedTools(client_wrapper=self._client_wrapper)
        return self._enhanced_tools

    @property
    def voice(self) -> "EnhancedVoice":
        if self._enhanced_voice is None:
            from .wrapper.voice.client import EnhancedVoice  # noqa: E402

            self._enhanced_voice = EnhancedVoice(client_wrapper=self._client_wrapper)
        return self._enhanced_voice


class AsyncPinnacle(AsyncPinnacleBase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **_accept_base_url(AsyncPinnacleBase, kwargs))
        self._enhanced_messages: typing.Optional["AsyncEnhancedMessages"] = None
        self._enhanced_tools: typing.Optional["AsyncEnhancedTools"] = None
        self._enhanced_voice: typing.Optional["AsyncEnhancedVoice"] = None

    @property
    def messages(self) -> "AsyncEnhancedMessages":
        if self._enhanced_messages is None:
            from .wrapper.messages.client import AsyncEnhancedMessages  # noqa: E402

            self._enhanced_messages = AsyncEnhancedMessages(client_wrapper=self._client_wrapper)
        return self._enhanced_messages

    @property
    def tools(self) -> "AsyncEnhancedTools":
        if self._enhanced_tools is None:
            from .wrapper.tools.client import AsyncEnhancedTools  # noqa: E402

            self._enhanced_tools = AsyncEnhancedTools(client_wrapper=self._client_wrapper)
        return self._enhanced_tools

    @property
    def voice(self) -> "AsyncEnhancedVoice":
        if self._enhanced_voice is None:
            from .wrapper.voice.client import AsyncEnhancedVoice  # noqa: E402

            self._enhanced_voice = AsyncEnhancedVoice(client_wrapper=self._client_wrapper)
        return self._enhanced_voice

from collections.abc import Sequence
from typing import Protocol

from .callable_tool import CallableTool


class LoadableTools(Protocol):
    @property
    def tools(self) -> Sequence[CallableTool]: ...

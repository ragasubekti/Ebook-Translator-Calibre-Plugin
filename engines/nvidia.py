from .openai import ChatgptTranslate

load_translations()  # type: ignore


class NvidiaTranslate(ChatgptTranslate):
    # https://build.nvidia.com/nvidia/nemotron-3.5-super-vl-120b-a12b/apireference
    # https://build.nvidia.com/nvidia/nemotron-3-ultra-550b-a55b/apireference
    name = 'NVIDIA'
    alias = 'NVIDIA (NIM)'
    endpoint = 'https://integrate.api.nvidia.com/v1/chat/completions'
    api_key_hint = 'nvapi-xxx'

    concurrency_limit = 5
    request_interval = 2.0
    request_timeout = 120.0
    # Back off for 30 seconds when the endpoint rejects a request with 429.
    rate_limit_wait = 30.0

    models: list[str] = [
        'nvidia/nemotron-3.5-super-vl-120b-a12b',
        'nvidia/nemotron-3-ultra-550b-a55b']
    model: str | None = models[0]

    # A custom model accepts the union of the efforts below. "high" is the
    # API default, but translation needs little reasoning, so "none" is the
    # default here.
    reasoning_efforts: list[str] = ['none', 'low', 'medium', 'high']
    reasoning_effort: str | None = 'none'

    def __init__(self):
        super().__init__()
        self.model = self.config.get('model', self.model)
        self.reasoning_effort = self.config.get(
            'reasoning_effort', self.reasoning_effort)
        # An effort saved for another model may be invalid for the current
        # one; fall back to the first effort, which every model accepts.
        efforts = self.get_reasoning_efforts(self.model)
        if self.reasoning_effort not in efforts:
            self.reasoning_effort = efforts[0]

    def get_models(self):
        return self.models

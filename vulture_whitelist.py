# The authorization interface exposes ping to callers. The Python client
# itself does not call it, so scanning src alone cannot find a reference.
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.client.ApiClient import ApiClient

IAuthorizationSource.ping
ApiClient.ping

from base64 import b64decode
from io import BytesIO

from javaobj import load


class OperationResponse:
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    NOT_LOGGED_RESPONSE: "OperationResponse"
    INCORRECT_SESSION_RESPONSE: "OperationResponse"
    CONNECTION_ERROR_RESPONSE: "OperationResponse"

    def __init__(self, code: int, body: object = None):
        self.code = code
        self.body = body

    @classmethod
    def from_string(cls, string: str) -> "OperationResponse":
        code_text, separator, payload = string.partition("|")
        try:
            code = int(code_text)
        except ValueError:
            return cls(cls.UNDEFINED_ERROR, string)
        if separator:
            try:
                return cls(code, cls._decode_payload(payload))
            except (ValueError, RuntimeError):
                return cls(cls.UNDEFINED_ERROR, payload)
        if code >= 0:
            return cls(code)
        return cls(cls.UNDEFINED_ERROR, string)

    @classmethod
    def _decode_payload(cls, payload: str) -> object:
        mode_text, separator, data = payload.partition("|")
        if not separator:
            raise ValueError("Missing payload separator")
        mode = int(mode_text)
        if mode == 1:
            return data
        if mode == 2:
            return cls._response_from_string(data)
        if mode == 3:
            return cls.from_string(data)
        raise ValueError(f"Unknown payload mode: {mode}")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        if self.body is not None:
            return f"{message}[{self.body}]"
        return message

    @staticmethod
    def _response_from_string(string: str) -> object:
        try:
            java_obj = load(BytesIO(b64decode(string)))
            return java_obj.value
        except Exception as error:
            raise RuntimeError(f"Deserialization error: {error}") from error


OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)

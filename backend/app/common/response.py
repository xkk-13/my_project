from typing import TypeVar,Generic,Optional
from pydantic import BaseModel

T = TypeVar('T')

class Response(BaseModel,Generic[T]):
    code: int
    message: str
    data: Optional[T] = None

    @classmethod
    def success(cls, data: T = None, message: str = "请求成功") -> 'Response[T]':
        return cls(code=200, message=message, data=data)

    @classmethod
    def error(cls, message: str, code: int = 400, data: T = None) -> 'Response[T]':
        """"
        业务错误统一返回方法
        ：param message：错误提示信息
        ：param code：义务错误码（默认400）
        ：param data：失败时可能带有的补充数据（比如表单校验错误的详情）
        """
        return cls(code=code, message=message, data=data)
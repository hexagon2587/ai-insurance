"""配置文件解析异常类定义

本模块定义了配置文件解析过程中可能出现的各种异常类型。
提供详细的错误信息和错误类型分类，便于错误处理和调试。
"""


class ConfigError(Exception):
    """配置文件错误基类
    
    所有配置相关异常的基类，提供统一的错误处理接口。
    """
    
    def __init__(self, message: str, error_code: str = None):
        """
        初始化配置错误
        
        Args:
            message (str): 错误消息
            error_code (str, optional): 错误代码
        """
        super().__init__(message)
        self.message = message
        self.error_code = error_code or self.__class__.__name__


class MissingRequiredParameterError(ConfigError):
    """缺少必需参数错误
    
    当配置文件中缺少必需的参数时抛出此异常。
    """
    
    def __init__(self, parameter_name: str):
        """
        初始化缺少必需参数错误
        
        Args:
            parameter_name (str): 缺少的参数名
        """
        message = f"缺少必需配置项: {parameter_name}"
        super().__init__(message, "MISSING_REQUIRED_PARAMETER")
        self.parameter_name = parameter_name


class InvalidEnumValueError(ConfigError):
    """无效枚举值错误
    
    当参数值不在预定义的枚举值范围内时抛出此异常。
    """
    
    def __init__(self, parameter_name: str, invalid_value: str, valid_values: list):
        """
        初始化无效枚举值错误
        
        Args:
            parameter_name (str): 参数名
            invalid_value (str): 无效的值
            valid_values (list): 有效值列表
        """
        message = f"无效的枚举值 '{invalid_value}' 用于参数 '{parameter_name}'，有效值: {', '.join(valid_values)}"
        super().__init__(message, "INVALID_ENUM_VALUE")
        self.parameter_name = parameter_name
        self.invalid_value = invalid_value
        self.valid_values = valid_values


class ValueOutOfRangeError(ConfigError):
    """值超出范围错误
    
    当参数值超出有效范围时抛出此异常。
    """
    
    def __init__(self, parameter_name: str, value: str, min_value=None, max_value=None):
        """
        初始化值超出范围错误
        
        Args:
            parameter_name (str): 参数名
            value (str): 超出范围的值
            min_value: 最小有效值
            max_value: 最大有效值
        """
        range_info = ""
        if min_value is not None and max_value is not None:
            range_info = f"，有效范围: {min_value}-{max_value}"
        elif min_value is not None:
            range_info = f"，最小值: {min_value}"
        elif max_value is not None:
            range_info = f"，最大值: {max_value}"
        
        message = f"参数 '{parameter_name}' 的值 '{value}' 超出有效范围{range_info}"
        super().__init__(message, "VALUE_OUT_OF_RANGE")
        self.parameter_name = parameter_name
        self.value = value
        self.min_value = min_value
        self.max_value = max_value


class ConfigFormatError(ConfigError):
    """配置文件格式错误
    
    当配置文件格式不符合规范时抛出此异常。
    """
    
    def __init__(self, line_number: int = None, line_content: str = None, reason: str = None):
        """
        初始化配置文件格式错误
        
        Args:
            line_number (int, optional): 错误行号
            line_content (str, optional): 错误行内容
            reason (str, optional): 错误原因
        """
        message_parts = ["配置文件格式错误"]
        
        if line_number is not None:
            message_parts.append(f"第{line_number}行")
        
        if line_content is not None:
            message_parts.append(f"内容: '{line_content}'")
        
        if reason is not None:
            message_parts.append(f"原因: {reason}")
        
        message = "，".join(message_parts)
        super().__init__(message, "CONFIG_FORMAT_ERROR")
        self.line_number = line_number
        self.line_content = line_content
        self.reason = reason


class ConfigFileNotFoundError(ConfigError):
    """配置文件不存在错误
    
    当指定的配置文件不存在时抛出此异常。
    """
    
    def __init__(self, file_path: str):
        """
        初始化配置文件不存在错误
        
        Args:
            file_path (str): 配置文件路径
        """
        message = f"配置文件不存在: {file_path}"
        super().__init__(message, "CONFIG_FILE_NOT_FOUND")
        self.file_path = file_path
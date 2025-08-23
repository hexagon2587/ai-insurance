"""应用配置模块

定义不同环境下的配置参数
"""

import os
from typing import Dict, Any


class Config:
    """基础配置类
    
    定义应用程序的基本配置参数
    """
    
    # Flask配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = False
    TESTING = False
    
    # 智谱AI配置
    ZHIPU_API_KEY = os.environ.get('ZHIPU_API_KEY')
    ZHIPU_MODEL = 'glm-4'
    
    # 应用配置
    CONFIG_FILE_PATH = 'info_new.txt'
    SESSION_TIMEOUT = 3600  # 1小时
    MAX_SESSIONS = 100
    
    # AI生成配置
    AI_TEMPERATURE = 0.7
    AI_MAX_TOKENS = 2000
    AI_TIMEOUT = 30
    
    @staticmethod
    def init_app(app):
        """初始化应用配置
        
        Args:
            app: Flask应用实例
        """
        pass


class DevelopmentConfig(Config):
    """开发环境配置"""
    
    DEBUG = True
    
    @classmethod
    def init_app(cls, app):
        """初始化开发环境配置
        
        Args:
            app: Flask应用实例
        """
        Config.init_app(app)


class ProductionConfig(Config):
    """生产环境配置"""
    
    DEBUG = False
    
    # 生产环境安全配置
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    @classmethod
    def init_app(cls, app):
        """初始化生产环境配置
        
        Args:
            app: Flask应用实例
        """
        Config.init_app(app)
        
        # 生产环境日志配置
        import logging
        from logging.handlers import RotatingFileHandler
        
        if not app.debug and not app.testing:
            if not os.path.exists('logs'):
                os.mkdir('logs')
            
            file_handler = RotatingFileHandler(
                'logs/quiz_app.log',
                maxBytes=10240000,
                backupCount=10
            )
            file_handler.setFormatter(logging.Formatter(
                '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
            ))
            file_handler.setLevel(logging.INFO)
            app.logger.addHandler(file_handler)
            
            app.logger.setLevel(logging.INFO)
            app.logger.info('Quiz application startup')


class TestingConfig(Config):
    """测试环境配置"""
    
    TESTING = True
    DEBUG = True
    
    # 测试环境使用内存数据库
    WTF_CSRF_ENABLED = False


# 配置映射
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(config_name: str = None) -> Config:
    """获取配置对象
    
    Args:
        config_name: 配置名称，如果为None则使用环境变量或默认配置
        
    Returns:
        Config: 配置对象实例
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    return config.get(config_name, config['default'])
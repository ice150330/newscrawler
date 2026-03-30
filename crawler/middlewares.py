"""
Scrapy下载器中间件
"""

import random
import logging
from scrapy import signals
from scrapy.downloadermiddlewares.retry import RetryMiddleware
from scrapy.utils.response import response_status_message

from config.settings import Config

logger = logging.getLogger(__name__)


class UserAgentMiddleware:
    """随机User-Agent中间件"""
    
    def __init__(self):
        self.user_agents = Config.CRAWLER.USER_AGENTS
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls()
    
    def process_request(self, request, spider):
        """为每个请求设置随机User-Agent"""
        ua = random.choice(self.user_agents)
        request.headers["User-Agent"] = ua
        return None


class RetryMiddleware(RetryMiddleware):
    """自定义重试中间件"""
    
    def __init__(self, settings):
        super().__init__(settings)
        self.max_retry_times = settings.getint("RETRY_TIMES")
    
    def process_response(self, request, response, spider):
        """处理响应"""
        if request.meta.get("dont_retry", False):
            return response
        
        # 检查是否被反爬（如返回验证码页面）
        if self._is_anti_spider(response):
            logger.warning(f"检测到反爬: {response.url}")
            reason = "anti_spider_detected"
            return self._retry(request, reason, spider) or response
        
        # 检查状态码
        if response.status in self.retry_http_codes:
            reason = response_status_message(response.status)
            return self._retry(request, reason, spider) or response
        
        return response
    
    def _is_anti_spider(self, response):
        """检测是否触发了反爬机制"""
        # 检查常见反爬特征
        anti_spider_keywords = [
            "验证码",
            "访问频率过高",
            "请稍后再试",
            "您的访问出现异常",
            "captcha",
            "access denied",
        ]
        
        content = response.text.lower()
        for keyword in anti_spider_keywords:
            if keyword.lower() in content:
                return True
        
        # 检查某些网站特有的反爬标识
        if response.status == 403:
            return True
        
        return False
    
    def _retry(self, request, reason, spider):
        """重试请求"""
        retries = request.meta.get("retry_times", 0) + 1
        
        if retries <= self.max_retry_times:
            logger.debug(f"重试 {request.url} (第{retries}次): {reason}")
            retry_req = request.copy()
            retry_req.meta["retry_times"] = retries
            retry_req.dont_filter = True
            return retry_req
        else:
            logger.error(f"请求失败: {request.url}, 原因: {reason}")
            return None


class ProxyMiddleware:
    """代理IP中间件（预留）"""
    
    def __init__(self, settings):
        self.enabled = settings.getbool("HTTPPROXY_ENABLED", False)
        self.proxy_list = []
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings)
    
    def process_request(self, request, spider):
        if not self.enabled:
            return None
        
        # 这里可以实现代理池逻辑
        # proxy = self.get_random_proxy()
        # request.meta["proxy"] = proxy
        return None

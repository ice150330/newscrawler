# 深度数据采集与分析方案

## 一、本地数据库表结构分析

### 1.1 核心表结构

```
┌─────────────────────────────────────────────────────────────────┐
│                     news_articles (新闻文章表)                    │
├─────────────────────────────────────────────────────────────────┤
│ 基础信息                                                         │
│   - id: 自增主键                                                  │
│   - url: 文章URL (唯一索引)                                       │
│   - url_hash: URL哈希(MD5)                                        │
│   - title: 标题 (必填)                                            │
│   - content: 正文内容 (Text)                                      │
│   - summary: 摘要                                                 │
│   - description: SEO描述                                          │
├─────────────────────────────────────────────────────────────────┤
│ 来源信息                                                         │
│   - source: 新闻源标识 (如: chinanews)                            │
│   - source_name: 新闻源名称 (如: 中国新闻网)                       │
│   - author: 作者                                                  │
│   - editor: 编辑                                                  │
│   - origin_source: 原始来源                                       │
├─────────────────────────────────────────────────────────────────┤
│ 时间信息                                                         │
│   - publish_time: 发布时间                                        │
│   - crawl_time: 爬取时间 (默认当前时间)                            │
│   - update_time: 更新时间                                         │
├─────────────────────────────────────────────────────────────────┤
│ 分类信息                                                         │
│   - category: 一级分类 (财经/国内/国际等)                          │
│   - subcategory: 二级分类                                         │
│   - tags: 标签 (逗号分隔)                                         │
│   - keywords_meta: SEO关键词                                      │
├─────────────────────────────────────────────────────────────────┤
│ 文章属性                                                         │
│   - article_type: 文章类型 (original/reprint)                     │
│   - word_count: 字数                                              │
│   - read_time: 预计阅读时间(分钟)                                  │
│   - location: 地理位置/地域                                        │
├─────────────────────────────────────────────────────────────────┤
│ 互动数据 (当前实现较少)                                           │
│   - view_count: 阅读量 (默认0)                                    │
│   - comment_count: 评论数 (默认0)                                 │
│   - like_count: 点赞数 (默认0)                                    │
│   - share_count: 分享数 (默认0)                                   │
├─────────────────────────────────────────────────────────────────┤
│ 媒体信息                                                         │
│   - thumbnail: 缩略图URL                                          │
│   - images: 图片列表 (JSON)                                       │
│   - videos: 视频列表 (JSON)                                       │
├─────────────────────────────────────────────────────────────────┤
│ 内容处理                                                         │
│   - content_hash: 内容哈希(MD5) - 用于去重                        │
│   - raw_html: 原始HTML (前50000字符)                              │
│   - is_analyzed: 是否已分析                                       │
│   - is_deleted: 是否删除                                          │
│   - is_duplicate: 是否重复                                        │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│              sentiment_analysis (情感分析结果表)                  │
├─────────────────────────────────────────────────────────────────┤
│   - article_id: 关联文章ID (外键)                                 │
│   - title_sentiment_score/label: 标题情感得分和标签                │
│   - content_sentiment_score/label: 正文情感得分和标签              │
│   - overall_sentiment_score/label: 综合情感得分和标签              │
│   - emotion_details: 细粒度情感详情 (JSON)                        │
│   - analysis_time: 分析时间                                       │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    keywords (关键词表)                           │
├─────────────────────────────────────────────────────────────────┤
│   - article_id: 关联文章ID                                        │
│   - keyword: 关键词                                               │
│   - weight: 权重/TF-IDF值                                         │
│   - pos_tag: 词性标注                                             │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    topics (主题表)                               │
│              topic_assignments (文章-主题关联表)                  │
├─────────────────────────────────────────────────────────────────┤
│ 支持LDA主题建模，每篇文章可属于多个主题                            │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│              daily_stats (每日统计表)                            │
├─────────────────────────────────────────────────────────────────┤
│   - 日期级别的聚合统计                                            │
│   - 情感分布统计 (positive/negative/neutral_count)                │
│   - 舆情指数 (anxiety/optimism/attention_index)                   │
│   - 热门关键词 (JSON)                                            │
│   - 主题分布 (JSON)                                              │
└─────────────────────────────────────────────────────────────────┘
```

---

## 二、中新网新闻页面数据解析

### 2.1 示例页面分析
**URL**: `https://www.chinanews.com/cj/2026/04-04/10598789.shtml`

#### 2.1.1 可从页面提取的数据

| 字段 | 提取方式 | 示例值 | 当前实现状态 |
|------|---------|--------|-------------|
| **URL** | 直接获取 | `https://www.chinanews.com/cj/2026/04-04/10598789.shtml` | ✅ 已实现 |
| **标题** | h1标签 / title标签 | `合肥往返迪拜国际货运航线成功首航` | ✅ 已实现 |
| **发布时间** | `.left-t::text` / URL解析 | `2026年04月04日 07:17` | ✅ 已实现 |
| **作者/来源** | 正文开头"中新社 合肥4月4日电 (记者 赵强)" | `中新社` / `赵强` | ⚠️ 部分实现 |
| **编辑** | 文末【编辑:曹子健】 | `曹子健` | ✅ 已实现 |
| **正文内容** | `div.left_zw p` | 完整正文 | ✅ 已实现 |
| **分类** | URL路径 `/cj/` | `财经` | ✅ 已实现 |
| **图片** | `div.left_zw img` | 首航图片URL | ✅ 已实现 |
| **地理位置** | 正文分析 | `合肥` / `迪拜` / `安徽` / `阿联酋` | ❌ 未实现 |

#### 2.1.2 页面Meta信息

```html
<meta name="description" content="...">
<meta name="keywords" content="...">
<meta property="og:title" content="...">
<meta property="og:description" content="...">
<meta property="og:image" content="...">
```

#### 2.1.3 正文中可提取的实体信息

```
【人员】
- 记者: 赵强
- 编辑: 曹子健
- 提及人员: 合肥物流控股集团有限公司相关负责人(未具名)

【地点】
- 出发地: 合肥新桥国际机场
- 目的地: 阿联酋迪拜
- 涉及区域: 安徽及周边地区、中东、欧洲、美洲、东亚

【组织机构】
- 合肥物流控股集团有限公司
- 合肥新桥国际机场

【事件】
- 合肥往返迪拜国际货运航线首航
- 满载约50吨货物
- 2025年该机场国际货运航班突破1000架次

【数据】
- 货物重量: 约50吨
- 起飞时间: 4日5时56分
- 2025年货邮吞吐量: 超4.5万吨
- 同比增长: 53%
```

---

## 三、全方位数据采集方案

### 3.1 当前已实现字段 (约70%)

```python
已实现 = {
    # 基础信息 (100%)
    'url', 'title', 'content', 'summary', 'description',
    
    # 来源信息 (80%)
    'source', 'source_name', 'editor', 'origin_source',  # 缺: author细化
    
    # 时间信息 (100%)
    'publish_time', 'crawl_time',
    
    # 分类信息 (80%)
    'category', 'subcategory',  # 缺: 智能标签生成
    
    # 媒体信息 (90%)
    'thumbnail', 'images',  # 缺: videos
    
    # 基础属性 (60%)
    'word_count', 'article_type',  # 缺: read_time计算, location
    
    # 互动数据 (10%)
    # 全部缺失 - 需要额外接口或JS渲染
}
```

### 3.2 待增强采集字段

#### 3.2.1 地理位置提取 (NER)

```python
# 使用NLP提取地理位置
import jieba
import jieba.posseg as pseg

def extract_locations(text: str) -> list:
    """从正文提取地理位置"""
    locations = []
    words = pseg.cut(text)
    for word, flag in words:
        if flag == 'ns':  # 地名
            locations.append(word)
    
    # 去重并保留主要地点
    return list(set(locations))[:5]  # 最多5个

# 示例输出: ['合肥', '迪拜', '阿联酋', '安徽', '中东']
```

#### 3.2.2 实体识别 (NER) - 扩展表

```sql
-- 新增实体表
CREATE TABLE entities (
    id INT PRIMARY KEY AUTO_INCREMENT,
    article_id INT NOT NULL,
    entity_name VARCHAR(100) NOT NULL,  -- 实体名称
    entity_type VARCHAR(20) NOT NULL,   -- 类型: PERSON/ORG/LOC/GPE/EVENT
    entity_value VARCHAR(200),          -- 标准化值
    start_pos INT,                      -- 起始位置
    end_pos INT,                        -- 结束位置
    confidence FLOAT,                   -- 置信度
    FOREIGN KEY (article_id) REFERENCES news_articles(id)
);

-- 索引
CREATE INDEX idx_entity_name ON entities(entity_name);
CREATE INDEX idx_entity_type ON entities(entity_type);
```

#### 3.2.3 互动数据采集方案

| 平台 | 采集方式 | 难度 | 备注 |
|------|---------|------|------|
| 阅读量 | JS渲染/私有API | 高 | 需要Splash/Playwright |
| 评论数 | 评论接口 | 中 | 需分析XHR请求 |
| 点赞数 | 社交分享API | 中 | 微博/微信分享计数 |
| 转发数 | 同上 | 中 | 同上 |

**技术方案**：
```python
# 使用Playwright获取动态数据
from playwright.async_api import async_playwright

async def fetch_dynamic_data(url: str) -> dict:
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(url)
        
        # 等待并提取阅读量
        view_count = await page.eval_on_selector(
            '.view-count', 
            'el => el.textContent'
        )
        
        await browser.close()
        return {'view_count': view_count}
```

#### 3.2.4 阅读时间计算

```python
def calculate_read_time(content: str) -> int:
    """计算预计阅读时间"""
    # 中文字符 + 英文单词
    chinese_chars = len([c for c in content if '\u4e00' <= c <= '\u9fff'])
    english_words = len(content.split())
    
    # 平均阅读速度: 中文 300字/分钟, 英文 200词/分钟
    total_minutes = (chinese_chars / 300) + (english_words / 200)
    return max(1, round(total_minutes))
```

---

## 四、数据采集增强实现

### 4.1 增强版中新网爬虫

```python
class EnhancedChinaNewsSpider(ChinaNewsSpider):
    """增强版中新网爬虫 - 全方位数据采集"""
    
    name = "chinanews_enhanced"
    
    def parse_detail(self, response: Response) -> NewsItem:
        # 1. 调用父类基础提取
        item = super().parse_detail(response)
        if not item:
            return None
            
        # 2. 地理位置提取
        item['location'] = self._extract_location(response, item['content'])
        
        # 3. 实体识别
        entities = self._extract_entities(item['content'])
        item['entities'] = entities  # 存储到extra字段或通过Pipeline处理
        
        # 4. 关键数据提取
        item['key_data'] = self._extract_key_data(item['content'])
        
        # 5. 阅读时间
        item['read_time'] = self._calculate_read_time(item['content'])
        
        return item
    
    def _extract_location(self, response: Response, content: str) -> str:
        """提取主要地理位置"""
        import jieba.posseg as pseg
        
        locations = []
        # 从正文提取地名
        words = pseg.cut(content[:500])  # 只分析前500字
        for word, flag in words:
            if flag == 'ns' and len(word) >= 2:
                locations.append(word)
        
        # 返回最频繁出现的地点
        if locations:
            from collections import Counter
            most_common = Counter(locations).most_common(1)[0][0]
            return most_common
        
        # 后备: 从URL分类推断
        category = self._extract_category(response.url)
        location_map = {
            '国内': '中国',
            '港澳': '香港/澳门',
            '台湾': '台湾',
            '大湾区': '粤港澳大湾区',
        }
        return location_map.get(category, '其他')
    
    def _extract_entities(self, content: str) -> list:
        """使用NER提取实体"""
        # 可以使用HanLP/jieba/百度NLP等工具
        entities = []
        
        # 简单规则提取: 记者/编辑
        import re
        
        # 提取记者
        reporter_match = re.search(r'[(（](记者|通讯员)\s*([^)）]+)[)）]', content)
        if reporter_match:
            entities.append({
                'name': reporter_match.group(2).strip(),
                'type': 'PERSON',
                'role': 'reporter'
            })
        
        return entities
    
    def _extract_key_data(self, content: str) -> dict:
        """提取关键数据点"""
        import re
        
        data = {
            'numbers': [],
            'percentages': [],
            'dates': []
        }
        
        # 提取数字 (带单位)
        number_pattern = r'(\d+(?:\.\d+)?)\s*(吨|架次|万吨|亿元|万人|%)'
        for match in re.finditer(number_pattern, content):
            data['numbers'].append({
                'value': match.group(1),
                'unit': match.group(2),
                'context': content[max(0, match.start()-20):match.end()+20]
            })
        
        return data
```

### 4.2 Pipeline增强 - 实体存储

```python
class EntityExtractionPipeline:
    """实体提取与存储Pipeline"""
    
    def process_item(self, item, spider):
        if 'entities' in item:
            self._save_entities(item['article_id'], item['entities'])
        return item
    
    def _save_entities(self, article_id: int, entities: list):
        """保存到entities表"""
        from database.models import session_scope, Entity
        
        with session_scope() as session:
            for ent in entities:
                entity = Entity(
                    article_id=article_id,
                    entity_name=ent['name'],
                    entity_type=ent['type'],
                    entity_value=ent.get('value'),
                    confidence=ent.get('confidence', 1.0)
                )
                session.add(entity)
```

---

## 五、数据应用与分析

### 5.1 可生成的洞察

```
基于上述采集数据，可以生成：

1. 【地域分析】
   - 新闻地域分布热力图
   - 跨区域关联分析 (如"合肥-迪拜"航线)

2. 【人物关系】
   - 记者报道领域分析
   - 机构发言频率统计

3. 【事件追踪】
   - 航线开通事件的后续报道
   - 时间线构建

4. 【数据提取】
   - 货运量趋势 (50吨 -> 4.5万吨 -> ...)
   - 增长率计算 (53%)

5. 【情感趋势】
   - 不同地域新闻的情感倾向
   - 事件类型与情感关联
```

### 5.2 新增API建议

```python
# 1. 地域分析API
@router.get("/analysis/geo-distribution")
async def get_geo_distribution():
    """获取新闻地域分布"""
    
# 2. 实体查询API
@router.get("/entities/search")
async def search_entities(name: str):
    """搜索实体相关新闻"""
    
# 3. 事件追踪API
@router.get("/analysis/event-timeline")
async def get_event_timeline(keyword: str):
    """获取事件时间线"""
```

---

## 六、实施优先级

| 优先级 | 功能 | 工作量 | 价值 |
|--------|------|--------|------|
| P0 | 地理位置自动提取 | 2h | 高 |
| P0 | 阅读时间计算 | 30min | 中 |
| P1 | entities实体表 | 4h | 高 |
| P1 | NER实体识别 | 4h | 高 |
| P2 | 互动数据采集 | 8h | 中 |
| P2 | 关键数据提取 | 3h | 中 |
| P3 | 事件追踪分析 | 8h | 高 |

---

## 七、总结

当前系统已覆盖 **~70%** 的可采集字段，主要缺失：
1. **地理位置**: 需添加NER提取
2. **互动数据**: 需动态渲染技术
3. **实体关系**: 需新增entities表和NLP处理
4. **关键数据**: 需正则/规则提取

通过上述增强，可实现 **90%+** 的数据完整度，支持更深度的分析和洞察。

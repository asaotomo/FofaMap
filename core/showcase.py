"""Documentation examples with reference queries, never automatic planner overrides.

The runtime agent interprets example sentences through its ordinary AI workflow.
Catalog queries remain useful for documentation and explicit offline inspection.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from core.rules import PHP2SHELL_AFFECTED_QUERY as _PHP2SHELL_AFFECTED
from core.rules import PHP2SHELL_EXPOSURE_FALLBACK


def _month_start(today: date | None = None) -> str:
    current = today or date.today()
    return current.replace(day=1).isoformat()


def _week_start(today: date | None = None) -> str:
    current = today or date.today()
    return (current - timedelta(days=current.weekday())).isoformat()


_SEARCH_FIELDS = ("host", "ip", "port", "protocol", "title", "domain")

@dataclass(frozen=True)
class ShowcaseExample:
    prompt: str
    action: str
    query: str = ""
    purpose: str = ""
    stats_fields: tuple[str, ...] = ()
    fields: tuple[str, ...] = ()
    max_records: int | None = None
    page_size: int | None = None
    max_pages: int | None = None
    sample: bool = False
    target: str | None = None
    after: str | None = None
    min_tier: str = ""
    fallback_query: str = ""
    prompt_en: str = ""

    def resolved_query(self, today: date | None = None) -> str:
        if not self.query:
            return ""
        if self.after == "month":
            return f'{self.query} && after="{_month_start(today)}"'
        if self.after == "week":
            return f'{self.query} && after="{_week_start(today)}"'
        return self.query

    def as_plan(self, today: date | None = None) -> dict[str, object]:
        query = self.resolved_query(today)
        queries = [{"query": query, "purpose": self.purpose, "strategy": "precision"}] if query else []
        return {
            "action": self.action,
            "target": self.target or "",
            "queries": queries,
            "stats_fields": list(self.stats_fields),
            "fields": list(self.fields),
            "scan": {
                "recommended": False,
                "reason": "内置样例只做检索、统计或主机画像，不主动扫描。",
                "template_ids": [],
                "severities": [],
            },
        }


_OA = 'city="Nanjing" && (app="致远互联-OA" || app="泛微-协同办公OA")'

# Official placeholder examples. Every entry here must have been run live in
# both languages (real model/tool plan and real FOFA/MCP output) before it is
# added to the prompt-rotation pool. Keep this list limited to bounded,
# typical scenarios that demonstrate current product capabilities.
SHOWCASES: tuple[ShowcaseExample, ...] = (
    ShowcaseExample(
        "查找深圳市使用 Nginx 的网站，只要前 20 条，每页 10 条，不要扫描",
        "fofa_search",
        'app="Nginx" && city="Shenzhen" && country="CN"',
        "深圳市 Nginx 网站，最多 20 条，每页 10 条",
        fields=_SEARCH_FIELDS,
        max_records=20,
        page_size=10,
        max_pages=2,
        prompt_en="Find websites using Nginx in Shenzhen; return only the first 20, 10 per page, and do not scan",
    ),
    ShowcaseExample(
        "收集清华大学的子域名网站，只要前 10 条，不要扫描",
        "fofa_search",
        'domain="tsinghua.edu.cn"',
        "清华大学域名下的网站，最多 10 条",
        fields=_SEARCH_FIELDS,
        max_records=10,
        page_size=10,
        max_pages=1,
        prompt_en="Collect subdomain websites of Tsinghua University; return only the first 10 and do not scan",
    ),
    ShowcaseExample(
        "查找南京市的致远和泛微 OA，只要前 10 条，不要扫描",
        "fofa_search",
        _OA,
        "南京市致远与泛微 OA，最多 10 条",
        fields=(*_SEARCH_FIELDS, "product"),
        max_records=10,
        page_size=10,
        max_pages=1,
        prompt_en="Find Seeyon or Weaver OA systems in Nanjing; return only the first 10 and do not scan",
    ),
    ShowcaseExample(
        "统计中国境内暴露的 Redis，按组织、端口和协议分布",
        "stat_query",
        'app="Redis" && country="CN"',
        "中国境内 Redis 的组织、端口和协议分布",
        ("org", "port", "protocol"),
        prompt_en="Count exposed Redis instances in China by organization, port and protocol",
    ),
    ShowcaseExample(
        "查询全球 Redis 的分布情况",
        "stat_query",
        'app="Redis"',
        "全球 Redis 的多维度分布；宽泛需求由 AI 选择互补维度",
        ("country", "org", "port", "protocol", "server"),
        prompt_en="Show the global distribution of Redis",
    ),
    ShowcaseExample(
        "统计上海市 ThinkPHP 网站的标题、端口和服务器分布",
        "stat_query",
        'app="ThinkPHP" && city="Shanghai" && country="CN"',
        "上海市 ThinkPHP 的标题、端口和服务器分布",
        ("title", "port", "server"),
        prompt_en="Count the titles, ports and servers of ThinkPHP websites in Shanghai",
    ),
    ShowcaseExample(
        "统计广东省 Apache 网站的操作系统分布",
        "stat_query",
        'app="APACHE-HTTP_Server" && region="广东"',
        "广东省 Apache 网站的操作系统分布",
        ("os",),
        prompt_en="Count the operating systems of Apache websites in Guangdong",
    ),
    ShowcaseExample(
        "查看 www.baidu.com 的主机画像，并检测端口是否存活",
        "host_query",
        purpose="www.baidu.com 的主机聚合画像与端口存活探测",
        target="www.baidu.com",
        prompt_en="Profile the host www.baidu.com and check whether its ports are alive",
    ),
    ShowcaseExample(
        "查看 8.8.8.8 的主机画像",
        "host_query",
        purpose="8.8.8.8 的主机聚合画像",
        target="8.8.8.8",
        prompt_en="Profile the host 8.8.8.8",
    ),
    ShowcaseExample(
        "查询和百度官网 icon 相同的中国境内资产，只要前 10 条",
        "icon_query",
        purpose="按百度官网图标真实 MurmurHash3 反查中国境内相同图标候选；来源站点不是结果范围",
        fields=_SEARCH_FIELDS,
        max_records=10,
        page_size=10,
        max_pages=1,
        target="百度官网",
        prompt_en="Find assets in China with the same favicon icon as Baidu's official website; return only the first 10",
    ),
    ShowcaseExample(
        "计算 https://www.baidu.com 的网站图标 Hash，并反查中国境内具有相同图标 Hash 的资产，只要前 10 条",
        "icon_query",
        purpose="计算来源 URL 的真实图标 Hash，并反查中国境内相同 Hash 候选",
        fields=_SEARCH_FIELDS,
        max_records=10,
        page_size=10,
        max_pages=1,
        target="https://www.baidu.com",
        prompt_en=(
            "Compute the favicon hash for https://www.baidu.com and find assets in China with the same icon hash; "
            "return only the first 10"
        ),
    ),
    ShowcaseExample(
        "排查 MongoDB 高危漏洞暴露资产，只要前 10 条，不要扫描",
        "fofa_search",
        'app="MongoDB"',
        "MongoDB 高危漏洞的暴露资产候选；版本、补丁与漏洞状态需复核",
        fields=_SEARCH_FIELDS,
        max_records=10,
        page_size=10,
        max_pages=1,
        prompt_en="Check high-risk MongoDB vulnerability exposure; return only the first 10 and do not scan",
    ),
)

# Offline documentation/reference examples. These are intentionally NOT part of
# the placeholder rotation; tier-dependent or time-sensitive reference entries
# stay available for catalog tests without being advertised as prompt samples.
REFERENCE_SHOWCASES: tuple[ShowcaseExample, ...] = (
    ShowcaseExample(
        "查询最新的 php2shell 漏洞资产，统计端口",
        "stat_query",
        _PHP2SHELL_AFFECTED,
        "PHP2Shell 受影响版本的端口。版本号只说明暴露面，不能判定漏洞。",
        ("port",),
        min_tier="business",
        fallback_query=PHP2SHELL_EXPOSURE_FALLBACK,
    ),
)

SHOWCASE_PROMPTS: tuple[str, ...] = tuple(item.prompt for item in SHOWCASES)
SHOWCASE_PROMPTS_EN: tuple[str, ...] = tuple(item.prompt_en for item in SHOWCASES)
_BY_PROMPT = {
    key: item
    for item in (*SHOWCASES, *REFERENCE_SHOWCASES)
    for key in (item.prompt, item.prompt_en)
    if key
}


def showcase_for(intent: str) -> ShowcaseExample | None:
    return _BY_PROMPT.get(intent.strip())

from types import SimpleNamespace

from scrapy.http import Request
from scrapy.settings import Settings

from vecrawler.middlewares import RandomUserAgentMiddleware


def build(agents):
    crawler = SimpleNamespace(settings=Settings({"USER_AGENTS": agents}))
    return RandomUserAgentMiddleware.from_crawler(crawler)


def test_sets_a_user_agent_from_the_pool():
    agents = ["agent-a", "agent-b"]
    request = Request("https://example.com")

    assert build(agents).process_request(request) is None
    assert request.headers.get("User-Agent") in [a.encode() for a in agents]


def test_empty_pool_leaves_request_alone():
    request = Request("https://example.com", headers={"User-Agent": "mine"})

    build([]).process_request(request)

    assert request.headers["User-Agent"] == b"mine"

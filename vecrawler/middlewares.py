import random


class RandomUserAgentMiddleware:
    """Assign a random User-Agent header to each outgoing request.

    The pool is read from the USER_AGENTS setting; if it is empty the
    middleware leaves the request untouched.
    """

    def __init__(self, user_agents):
        self.user_agents = user_agents

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getlist("USER_AGENTS"))

    def process_request(self, request, spider):
        if self.user_agents:
            request.headers["User-Agent"] = random.choice(self.user_agents)
        return None

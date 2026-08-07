from broker.broker import Broker


class BrokerService:
    """
    Service layer for broker operations.
    """

    def __init__(self):
        self.broker = Broker()

    async def recommend(self, user_request: str):
        return await self.broker.recommend(user_request)
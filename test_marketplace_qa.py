from marketplace_qa import MarketplaceQuestion, answer_question


class FakeClient:
    def embed(self, text):
        return [0.1, 0.2]

    def post(self, path, payload):
        if path.endswith("/vector/query"):
            return {"matches": [{"metadata": {"text": "Seller confirmed dispatch; buyer tracking is pending."}}]}
        return {"results": [{"document": "Seller confirmed dispatch; buyer tracking is pending."}]}


def test_dispatch_update_routes_to_seller_followup():
    result = answer_question(FakeClient(), MarketplaceQuestion("Where is my order?", "buyer-7"))
    assert result == {"answer": "Seller confirmed dispatch; buyer tracking is pending.", "handoff": "seller_followup"}


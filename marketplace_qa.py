import json
import os
import time
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code, self.status = code, status


class InfraiClient:
    def __init__(self, base_url: str = "https://api.infrai.cc"):
        self.base_url = base_url.rstrip("/")
        self.key = os.environ["INFRAI_API_KEY"]

    def post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload).encode()
        for attempt in range(3):
            req = Request(self.base_url + path, data=body, method="POST", headers={
                "Authorization": f"Bearer {self.key}", "Content-Type": "application/json"})
            try:
                with urlopen(req, timeout=30) as response:
                    status, raw = response.status, response.read()
            except HTTPError as exc:
                status, raw = exc.code, exc.read()
            except URLError as exc:
                if attempt == 2:
                    raise RuntimeError(str(exc)) from exc
                time.sleep(2 ** attempt)
                continue
            envelope = json.loads(raw)
            if not envelope.get("ok"):
                if status == 429 and attempt < 2:
                    time.sleep(2 ** attempt)
                    continue
                error = envelope.get("error", {})
                raise InfraiError(error.get("code", "REQUEST_FAILED"), error, status)
            return envelope["data"]
        raise RuntimeError("request retries exhausted")

    def embed(self, text: str) -> list[float]:
        data = self.post("/v1/embeddings", {"input": text, "model": "text-embedding-3-small"})
        return data["data"][0]["embedding"]


@dataclass(frozen=True)
class MarketplaceQuestion:
    question: str
    buyer_id: str


def answer_question(client: InfraiClient, question: MarketplaceQuestion) -> dict[str, Any]:
    embedding = client.embed(question.question)
    matches = client.post("/v1/vector/query", {
        "collection": "marketplace_docs", "embedding": embedding, "top_k": 8,
        "filter": {"buyer_id": question.buyer_id}, "include_metadata": True})
    candidates = [item["metadata"]["text"] for item in matches.get("matches", [])]
    if not candidates:
        return {"answer": "No matching marketplace update found.", "handoff": "review"}
    ranked = client.post("/v1/ai/rerank", {
        "query": question.question, "candidates": candidates, "top_k": 3,
        "model": "auto", "vendor": "cohere"})
    answer = ranked["results"][0]["document"]
    handoff = "seller_followup" if "seller" in answer.lower() else "buyer_reply"
    return {"answer": answer, "handoff": handoff}

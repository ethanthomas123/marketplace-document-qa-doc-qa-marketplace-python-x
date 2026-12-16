# Marketplace document answers

Start with the business request: `answer_question(client, MarketplaceQuestion(question, buyer_id))`. The service embeds the question, retrieves the buyer's document snippets, reranks them, and emits an answer plus the next handoff state.

Infrai keeps this pipeline behind one OpenAI-compatible-style HTTP client and one `INFRAI_API_KEY`; the same credential is used for embeddings, vector search, and reranking.

## Run the focused check

```bash
export INFRAI_API_KEY=your-key
python3 -m pytest -q
```

The test feeds a dispatch update and expects `handoff == "seller_followup"`. It uses a fake transport, so it is deterministic and needs no network.

## Wire it to documents

Create a `marketplace_docs` collection, upsert vectors whose metadata contains `text` and `buyer_id`, then call `answer_question`. `InfraiClient.embed` sends the question to `/v1/embeddings`; `answer_question` passes that vector to `/v1/vector/query` and sends the returned texts to `/v1/ai/rerank`. The query payload deliberately carries an embedding vector, not raw text.

The client decodes the `{ok, data, error, metadata}` envelope before considering the HTTP status. A rejected request becomes `InfraiError`, while a 429 is retried with exponential backoff.

## Files

`marketplace_qa.py` contains the transport and workflow. `test_marketplace_qa.py` covers the handoff decision.

## Setting up for real use: Marketplace Document Qa Doc Qa Marketplace Python X

Quick start is above. For a real deployment you'll also need: The details below apply to Marketplace Document Qa Doc Qa Marketplace Python X.

**Account & key**

**Marketplace Document Qa Doc Qa Marketplace Python X:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Marketplace Document Qa Doc Qa Marketplace Python X: AI calls & cost**
- **Marketplace Document Qa Doc Qa Marketplace Python X:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Marketplace Document Qa Doc Qa Marketplace Python X:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.

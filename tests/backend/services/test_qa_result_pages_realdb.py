"""qa 结果页数据层在真实 PG 可写可读。

沿用 tests/conftest.py 真实 PG 基座，QaResultDao 走 insert→list_paged→get 完整往返。
无 PG 环境下跳过。
"""
from __future__ import annotations

import os
import uuid6
from sqlalchemy import text

import pytest

from backend.data.dao.business.qa_result_dao import QaResultDao

pytestmark = pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL"),
    reason="需 TEST_DATABASE_URL 真实 PG（qa 结果页数据层）",
)

_AUDIT = {
    "create_user_id": 1,
    "update_user_id": 1,
    "create_tenant_id": 1,
    "update_tenant_id": 1,
}


async def test_qa_result_dao_roundtrip(pg_session) -> None:
    rid = str(uuid6.uuid7())
    try:
        await QaResultDao.insert(
            record={
                "id": rid,
                "trace_id": "t",
                "tenant_id": 1,
                "user_id": 1,
                "turn_id": str(uuid6.uuid7()),
                "agent_type": "qa",
                "question": "Q",
                "answer": "A",
                "answer_mode": "direct",
                "query_type": "qa",
                "confidence": 0.9,
                "retrieved_contexts": [],
                "sources": [],
                "reference_answer": "ref",
                "latency_ms": 1,
                "token_usage": {},
                "enable_web_search": False,
                "status": "success",
                "error_msg": None,
                "extra": {},
            },
            audit=_AUDIT,
        )
        rows, total = await QaResultDao.list_paged(
            tenant_id=1, page=1, page_size=10
        )
        assert total >= 1
        assert any(r["id"] == rid for r in rows)
        detail = await QaResultDao.get(result_id=rid, tenant_id=1)
        assert detail["id"] == rid
    finally:
        await pg_session.execute(
            text("DELETE FROM agent_qa_results WHERE id=:id"), {"id": rid}
        )
        await pg_session.commit()

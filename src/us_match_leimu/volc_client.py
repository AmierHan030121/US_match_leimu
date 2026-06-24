from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests


@dataclass
class VolcKnowledgeClient:
    api_key: str
    service_resource_id: str
    domain: str = "api-knowledgebase.mlp.cn-beijing.volces.com"
    timeout: int = 60

    def chat(self, query: str) -> Any:
        payload: Dict[str, Any] = {
            "service_resource_id": self.service_resource_id,
            "messages": [{"role": "user", "content": query}],
            "stream": False,
        }
        response = requests.post(
            f"http://{self.domain}/api/knowledge/service/chat",
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json;charset=UTF-8",
                "Host": self.domain,
                "Authorization": f"Bearer {self.api_key}",
            },
            json=payload,
            timeout=self.timeout,
        )
        response.encoding = "utf-8"
        response.raise_for_status()
        return _parse_response(response.text)


def _parse_response(text: str) -> Any:
    try:
        return requests.models.complexjson.loads(text)
    except ValueError:
        return {"answer": text}


def make_client_from_env(env: Optional[Dict[str, str]] = None) -> VolcKnowledgeClient:
    import os

    values = env if env is not None else os.environ
    api_key = values.get("VOLCENGINE_KB_API_KEY", "").strip()
    service_resource_id = values.get("VOLCENGINE_KB_SERVICE_RESOURCE_ID", "kb-service-a3d015ba986dfc30").strip()
    domain = values.get("VOLCENGINE_KB_DOMAIN", "api-knowledgebase.mlp.cn-beijing.volces.com").strip()
    if not api_key:
        raise ValueError("VOLCENGINE_KB_API_KEY is required unless --dry-run is used")
    return VolcKnowledgeClient(
        api_key=api_key,
        service_resource_id=service_resource_id,
        domain=domain,
    )

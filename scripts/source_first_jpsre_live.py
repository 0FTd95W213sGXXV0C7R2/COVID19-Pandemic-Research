"""JPSRE MCP client for the authenticated Actions runner."""
import json
import os
import urllib.error
import urllib.request

from source_first_pipeline import ROOT, dump, now

ENDPOINT = "https://japan-public-statistics-engine-cnzivu5cq-allocation.vercel.app/api/mcp-v20"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Jpsre:
    def __init__(self, token, bypass=None):
        self.headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
        if bypass:
            self.headers["x-vercel-protection-bypass"] = bypass
        self.opener = urllib.request.build_opener(NoRedirect())
        self.sequence = 0

    def rpc(self, method, params):
        self.sequence += 1
        payload = json.dumps({"jsonrpc": "2.0", "id": self.sequence,
                              "method": method, "params": params}).encode()
        request = urllib.request.Request(ENDPOINT, payload, self.headers)
        with self.opener.open(request, timeout=30) as response:
            body = json.loads(response.read(2_000_001))
        if body.get("id") != self.sequence or "error" in body:
            raise ValueError("MCP response rejected")
        return body["result"]

    def initialize(self):
        result = self.rpc("initialize", {"protocolVersion": "2025-03-26",
                         "capabilities": {}, "clientInfo": {"name": "research-source-first", "version": "1"}})
        if result["serverInfo"]["name"] != "jpsre":
            raise ValueError("unexpected server")

    def call(self, name, arguments):
        result = self.rpc("tools/call", {"name": name, "arguments": arguments})
        if result.get("isError") is not False:
            raise ValueError("MCP tool rejected request")
        return json.loads(result["content"][0]["text"])


def main():
    token = os.environ.get("JPSRE_V20_API_KEY")
    result = {"recorded_at_jst": now(), "status": "HOLD_CREDENTIAL_NOT_AVAILABLE"}
    if token:
        try:
            client = Jpsre(token, os.environ.get("JPSRE_V20_BYPASS"))
            client.initialize()
            page = client.call("search_official_files", {"parameters": {
                "statsCode": "00450061", "surveyYears": "2025", "limit": "1"}})
            if not page.get("data"):
                raise ValueError("no official catalog")
            result["status"] = "AUTHENTICATED_CATALOG_READ"
        except urllib.error.HTTPError as exc:
            result.update(status="HOLD_HTTP", http_status=exc.code)
        except (ValueError, OSError, KeyError) as exc:
            result.update(status="HOLD_REQUEST_FAILED", error_type=type(exc).__name__)
    dump(ROOT / "data/audits/source_first/r377_jpsre_actions.json", result)


if __name__ == "__main__":
    main()

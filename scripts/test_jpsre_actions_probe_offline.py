"""Offline test of the Python probe embedded in an immutable workflow revision."""
import contextlib
import email.message
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import textwrap
import urllib.error
import urllib.parse
import urllib.request
from unittest.mock import patch

source = Path(sys.argv[1]).read_text()
body = textwrap.dedent(source.split("python3 - <<'PY'\n",1)[1].rsplit("          PY",1)[0])
target = "https://jpsre-v20-chatgpt.vercel.app/api/mcp-v20"
issuer_url = "https://pipelines.actions.githubusercontent.com/fixture?api-version=2.0"
credentials = ("mock-request", "mock-access")

def run(case, want, calls_expected):
    calls = []
    class Response(io.BytesIO):
        def __init__(self, data, ct):
            super().__init__(data)
            self.headers = email.message.Message()
            self.headers["Content-Type"] = ct
    class MockOpener:
        def open(self, req, timeout):
            assert timeout == 25
            u = urllib.parse.urlsplit(req.full_url)
            auth = req.get_header("Authorization")
            idx = len(calls)
            calls.append(req.get_method())
            if idx == 0:
                assert u.hostname == "pipelines.actions.githubusercontent.com"
                assert auth == "Bearer " + credentials[0]
                assert urllib.parse.parse_qs(u.query)["audience"] == [target + "#covid-research-catalog"]
                assert urllib.parse.parse_qs(u.query)["api-version"] == ["2.0"]
                token = {
                    "issuer_missing_value": None, "issuer_wrong_type": 123,
                    "issuer_bad_token": "mock access",
                }.get(case,credentials[1])
                doc = {} if case == "issuer_missing_value" else {"value":token}
                return Response(json.dumps(doc).encode(), "application/json")
            assert req.full_url == target and auth == "Bearer " + credentials[1]
            post = json.loads(req.data)
            method = ["", "initialize", "tools/list", "tools/call"][idx]
            assert post["method"] == method and post["id"] == idx
            if case in ("redirect", "unauthorized", "quota") and idx == 1:
                code = {"redirect":302,"unauthorized":401,"quota":429}[case]
                raise urllib.error.HTTPError(req.full_url,code,"response",{"Location":"https://invalid.example"},None)
            if case == "non_object" and idx == 1:
                return Response(b"[]","application/json")
            if case == "empty_content" and idx == 3:
                return Response(b'{"jsonrpc":"2.0","id":3,"result":{"isError":false,"content":[]}}',"application/json")
            if case == "html" and idx == 1:
                return Response(b"<html>test</html>","text/html")
            if case == "oversize" and idx == 1:
                return Response(b"x"*2_000_001,"application/json")
            if idx == 1:
                result = {"serverInfo":{"name":"jpsre"}}
            elif idx == 2:
                result = {"tools":[{"name":"search_official_files"}]}
                if case == "overprivilege":
                    result["tools"].append({"name":"submit_statistical_collection"})
            else:
                assert post["params"] == {"name":"search_official_files","arguments":{"parameters":{
                    "statsCode":"00450061","surveyYears":"2025","limit":"1"}}}
                status = 1 if case == "no_catalog" else 0
                result = {"isError":False,"content":[{"text":json.dumps({
                    "data":{"GET_DATA_CATALOG":{"RESULT":{"STATUS":status}}}})}]}
            return Response(json.dumps({"jsonrpc":"2.0","id":99 if case=="wrong_id" else idx,"result":result}).encode(),"application/json")
    def mock_builder(handler):
        assert handler.redirect_request(None,None,302,None,None,"https://invalid.example") is None
        return MockOpener()
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp)/"output"
        url = "https://evil.example/endpoint" if case == "issuer_spoof" else issuer_url
        creds={"ACTIONS_ID_TOKEN_REQUEST_URL":url,"ACTIONS_ID_TOKEN_REQUEST_TOKEN":credentials[0],"GITHUB_OUTPUT":str(output)}
        if case == "missing_env":
            del creds["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]
        log=io.StringIO()
        with patch.dict(os.environ,creds,clear=True), patch.object(urllib.request,"build_opener",mock_builder), contextlib.redirect_stdout(log):
            try:
                exec(compile(body,"pinned-workflow","exec"),{})
            except SystemExit as exc:
                exit_code = exc.code
            else:
                exit_code = 0
        assert exit_code == (0 if want == "AUTHENTICATED_CATALOG_READ" else 1), (case,exit_code)
        assert calls == calls_expected, (case,calls)
        assert log.getvalue() == want + "\n", (case,log.getvalue())
        assert output.read_text() == "status=" + want + "\n"
        assert not any(x in log.getvalue() or x in output.read_text() for x in credentials)
    return {"case":case,"status":want,"httpCalls":len(calls),"exitCode":exit_code,"outputsContainCredentials":False}
cases=[
    ("ok","AUTHENTICATED_CATALOG_READ",4),
    ("issuer_spoof","HOLD_OIDC_UNAVAILABLE",0),
    ("missing_env","HOLD_OIDC_UNAVAILABLE",0),
    ("issuer_missing_value","HOLD_OIDC_UNAVAILABLE",1),
    ("issuer_wrong_type","HOLD_OIDC_UNAVAILABLE",1),
    ("issuer_bad_token","HOLD_OIDC_UNAVAILABLE",1),
    ("non_object","HOLD_PROBE_RESPONSE",2),
    ("empty_content","HOLD_PROBE_RESPONSE",4),
    ("redirect","HOLD_HTTP_302",2),
    ("unauthorized","HOLD_HTTP_401",2),
    ("quota","HOLD_HTTP_429",2),
    ("html","HOLD_PROBE_RESPONSE",2),
    ("oversize","HOLD_PROBE_RESPONSE",2),
    ("wrong_id","HOLD_PROBE_RESPONSE",2),
    ("overprivilege","HOLD_PROBE_RESPONSE",3),
    ("no_catalog","HOLD_PROBE_RESPONSE",4)
]
results=[run(case,status,[] if not n else ["GET"]+["POST"]*(n-1)) for case,status,n in cases]
print(json.dumps(results,indent=2))

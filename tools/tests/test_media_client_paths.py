from unittest.mock import MagicMock, patch

import pytest

from tools.media_client import HttpClient


@pytest.mark.parametrize("path,encoded", [
    ("c01_李逍遥.png", "c01_%E6%9D%8E%E9%80%8D%E9%81%A5.png"),
    ("c02_李大娘 副本.png", "c02_%E6%9D%8E%E5%A4%A7%E5%A8%98%20%E5%89%AF%E6%9C%AC.png"),
    ("a%20b/%E6%9D%8E.png", "a%20b/%E6%9D%8E.png"),
])
def test_provider_download_preserves_query_and_preescaped_paths(path: str, encoded: str) -> None:
    query = "?variant=one%2Ftwo&v=1+2"
    with patch("tools.media_client.urllib.request.build_opener") as make:
        make.return_value.open.return_value.__enter__.return_value = MagicMock(status=200)
        HttpClient().get("http://127.0.0.1:8771/files/" + path + query)
        request = make.return_value.open.call_args.args[0]
        assert request.selector == "/files/" + encoded + query
        assert request.selector.isascii()

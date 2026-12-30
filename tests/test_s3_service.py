from unittest.mock import MagicMock, patch

import pytest
from botocore.exceptions import ClientError

from app.services import s3


def test_generate_presigned_upload_url_calls_boto3_put_object():
    mock_client = MagicMock()
    mock_client.generate_presigned_url.return_value = "https://example.s3.amazonaws.com/presigned"

    with patch.object(s3, "get_s3_client", return_value=mock_client):
        url = s3.generate_presigned_upload_url(
            file_key="attachments/abc/screen.png",
            content_type="image/png",
            expires_in=600,
        )

    assert url == "https://example.s3.amazonaws.com/presigned"
    mock_client.generate_presigned_url.assert_called_once()
    _, kwargs = mock_client.generate_presigned_url.call_args
    assert kwargs["ClientMethod"] == "put_object"
    assert kwargs["Params"]["Key"] == "attachments/abc/screen.png"
    assert kwargs["ExpiresIn"] == 600
    assert kwargs["HttpMethod"] == "PUT"


def test_generate_presigned_upload_url_wraps_client_error():
    mock_client = MagicMock()
    mock_client.generate_presigned_url.side_effect = ClientError(
        error_response={"Error": {"Code": "AccessDenied", "Message": "Access Denied"}},
        operation_name="PutObject",
    )

    with (
        patch.object(s3, "get_s3_client", return_value=mock_client),
        pytest.raises(RuntimeError, match="Could not generate upload URL"),
    ):
        s3.generate_presigned_upload_url(file_key="attachments/abc/denied.png")

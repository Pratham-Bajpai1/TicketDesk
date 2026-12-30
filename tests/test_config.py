from app.config import Settings


def test_database_uri_prefers_explicit_url():
    cfg = Settings(
        _env_file=None,
        DATABASE_URL="postgresql://user:pass@db.internal:5432/custom",
        DB_HOST="ignored-host",
        DB_USER="ignored-user",
        DB_NAME="ignored-db",
    )
    assert cfg.database_uri == "postgresql://user:pass@db.internal:5432/custom"


def test_database_uri_builds_postgres_url_from_components():
    cfg = Settings(
        _env_file=None,
        DATABASE_URL=None,
        DB_HOST="rds.example.com",
        DB_PORT=5433,
        DB_NAME="ticketdesk",
        DB_USER="admin",
        DB_PASSWORD="secret",
    )
    assert cfg.database_uri == "postgresql://admin:secret@rds.example.com:5433/ticketdesk"


def test_database_uri_falls_back_to_sqlite():
    cfg = Settings(
        _env_file=None,
        DATABASE_URL=None,
        DB_HOST=None,
        DB_USER=None,
        DB_NAME=None,
    )
    assert cfg.database_uri == "sqlite:///./ticketdesk.db"


def test_s3_bucket_name_precedence():
    both = Settings(
        _env_file=None,
        ATTACHMENTS_BUCKET="primary-bucket",
        AWS_S3_BUCKET_NAME="fallback-bucket",
    )
    assert both.s3_bucket_name == "primary-bucket"

    fallback = Settings(
        _env_file=None,
        ATTACHMENTS_BUCKET=None,
        AWS_S3_BUCKET_NAME="fallback-bucket",
    )
    assert fallback.s3_bucket_name == "fallback-bucket"

    default = Settings(
        _env_file=None,
        ATTACHMENTS_BUCKET=None,
        AWS_S3_BUCKET_NAME=None,
    )
    assert default.s3_bucket_name == "ticketdesk-attachments"


def test_cors_origins_parsing():
    assert Settings(_env_file=None, ALLOWED_ORIGINS="*").cors_origins == ["*"]
    assert Settings(_env_file=None, ALLOWED_ORIGINS="").cors_origins == ["*"]
    assert Settings(_env_file=None, ALLOWED_ORIGINS="   ").cors_origins == []
    assert Settings(
        _env_file=None,
        ALLOWED_ORIGINS="https://app.example.com, http://localhost:3000 ,",
    ).cors_origins == ["https://app.example.com", "http://localhost:3000"]

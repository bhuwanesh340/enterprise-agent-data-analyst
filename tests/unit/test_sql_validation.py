from app.services.sql_validation_service import validate_read_only_sql


def test_validate_read_only_sql_accepts_select():
    result = validate_read_only_sql("SELECT * FROM sales")
    assert result.is_valid is True
    assert result.is_read_only is True


def test_validate_read_only_sql_rejects_write_statement():
    result = validate_read_only_sql("DELETE FROM sales")
    assert result.is_valid is False
    assert result.is_read_only is False
    assert "Forbidden SQL keyword" in result.reason

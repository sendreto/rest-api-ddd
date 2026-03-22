import os
import logging
from unittest.mock import patch
from app.infrastructure.logger import setup_logger


def test_setup_logger_testing_env():
    # TESTING env var should be '1' due to conftest.py
    # and no TimedRotatingFileHandler should be added
    logger = setup_logger()

    # It should have StreamHandler (stdout)
    has_stream_handler = any(isinstance(h, logging.StreamHandler) and not isinstance(
        h, logging.handlers.TimedRotatingFileHandler) for h in logger.handlers)
    has_file_handler = any(isinstance(h, logging.handlers.TimedRotatingFileHandler) for h in logger.handlers)

    assert logger.level == logging.DEBUG
    assert has_stream_handler is True
    assert has_file_handler is False


@patch.dict(os.environ, {"TESTING": ""})
def test_setup_logger_production_env(tmp_path):
    # Mocking os.makedirs and TimedRotatingFileHandler to not create actual files outside tmp
    with patch('os.makedirs') as mock_makedirs, \
            patch('app.infrastructure.logger.TimedRotatingFileHandler') as mock_file_handler:

        # When TESTING is empty, it adds the file handler
        logger = setup_logger()

        mock_makedirs.assert_called_with("logs", exist_ok=True)
        # Check if the handler was created and added
        assert mock_file_handler.call_count == 1

        # We also want to restore logger state to avoid breaking other tests
        logger.handlers.clear()

import os
from unittest.mock import patch
from app.infrastructure.debugger import initialize_debugger


@patch.dict(os.environ, {"DEBUG_MODE": "true"})
def test_initialize_debugger_enabled():
    with patch('debugpy.is_client_connected', return_value=False), \
            patch('debugpy.listen') as mock_listen, \
            patch('builtins.print') as mock_print:

        initialize_debugger()

        mock_listen.assert_called_once_with(("0.0.0.0", 5678))
        mock_print.assert_called_with("Debugger ativo e escutando em 0.0.0.0:5678")


@patch.dict(os.environ, {"DEBUG_MODE": "true"})
def test_initialize_debugger_already_connected():
    with patch('debugpy.is_client_connected', return_value=True), \
            patch('debugpy.listen') as mock_listen:

        initialize_debugger()

        mock_listen.assert_not_called()


@patch.dict(os.environ, {"DEBUG_MODE": "false"})
def test_initialize_debugger_disabled():
    with patch('builtins.__import__') as mock_import:
        initialize_debugger()
        # debugpy shouldn't even be imported
        for call in mock_import.call_args_list:
            assert call[0][0] != 'debugpy'


@patch.dict(os.environ, {"DEBUG_MODE": "true"})
def test_initialize_debugger_import_error():
    # Simulate debugpy not installed
    original_import = __import__

    def mock_import(name, *args, **kwargs):
        if name == 'debugpy':
            raise ImportError()
        return original_import(name, *args, **kwargs)

    with patch('builtins.__import__', side_effect=mock_import), \
            patch('builtins.print') as mock_print:

        initialize_debugger()

        mock_print.assert_called_with("Erro: 'debugpy' não está instalado. Adicione ao requirements.txt.")


@patch.dict(os.environ, {"DEBUG_MODE": "true"})
def test_initialize_debugger_runtime_error():
    with patch('debugpy.is_client_connected', side_effect=RuntimeError()):
        initialize_debugger()
        # Should just pass silently
        pass

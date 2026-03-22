import os


def initialize_debugger():
    """
    Inicializa o debugpy se a variável de ambiente DEBUG_MODE for 'true'.
    """
    debug_mode = os.getenv("DEBUG_MODE", "false").lower() == "true"

    if debug_mode:
        try:
            import debugpy  # type: ignore
            listen_address = ("0.0.0.0", 5678)

            if not debugpy.is_client_connected():
                debugpy.listen(listen_address)
                print(f"Debugger ativo e escutando em {listen_address[0]}:{listen_address[1]}")

        except ImportError:
            print("Erro: 'debugpy' não está instalado. Adicione ao requirements.txt.")
        except RuntimeError:
            pass

# Ponto de entrada da aplicação

import storage
from gui import App
from sample_data import popular_exemplo
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('main')

def main():
    storage.init_db()
    try:
        popular_exemplo()
    except Exception:
        logger.info("Dados de exemplo já carregados ou erro ao carregar")
    app = App()
    app.mainloop()

if __name__ == '__main__':
    main()


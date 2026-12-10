import logging
from damply import dirs
logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(filename=dirs.LOGS / "scrump.log", level=logging.INFO)
    logger.info('Started')
    for k in range(len('lmao')):
        print(k)
    logger.info('Finished')

if __name__ == "__main__":
    main()
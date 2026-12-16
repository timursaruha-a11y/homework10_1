import logging
import os
from typing import Union

# Получаем путь к корню проекта и создаем папку logs
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

# Создаем логер для модуля masks
logger = logging.getLogger("masks")
logger.setLevel(logging.DEBUG)

# Настраиваем запись в файл masks.log в режиме перезаписи ('w')
log_file = os.path.join(LOGS_DIR, "masks.log")
file_handler = logging.FileHandler(log_file, mode="w", encoding="utf-8")

# Формат: метка времени, название модуля, уровень серьезности, сообщение
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


def get_mask_card_number(card_number: Union[int, str]) -> str:
    """Функция маскировки номера банковской карты"""
    logger.info(f"Начало маскирования номера карты: {card_number}")
    str_card = str(card_number).replace(" ", "")
    masked = f"{str_card[:6]}{'*' * 6}{str_card[-4:]}"
    result = " ".join(masked[i : i + 4] for i in range(0, len(masked), 4))
    logger.info("Номер карты успешно замаскирован")
    return result


def get_mask_account(accaut_number: Union[int, str]) -> str:
    """Функция получает на входе номер счета и возвращает ** и последние 4 цифры счета *"""
    logger.info(f"Начало маскирования номера счета: {accaut_number}")
    result = "**" + str(accaut_number)[-4:]
    logger.info("Номер счета успешно замаскирован")
    return result

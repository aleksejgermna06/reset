import re
from datetime import datetime
from typing import Dict, Tuple


class PaymentValidator:

    @staticmethod
    def validate_card(card_data: Dict) -> Tuple[bool, str]:

        card_number = card_data.get('card_number', '').replace(' ', '').replace('-', '')
        expiry = card_data.get('expiry', '')
        cvv = card_data.get('cvv', '')
        cardholder = card_data.get('cardholder', '')

        if not card_number or len(card_number) != 16:
            return False, "Некорректный номер карты"

        if not card_number.isdigit():
            return False, "Номер карты должен содержать только цифры"

        if not PaymentValidator._luhn_check(card_number):
            return False, "Некорректный номер карты"

        if not expiry or not re.match(r'^\d{2}/\d{2}$', expiry):
            return False, "Некорректный срок действия (используйте формат ММ/ГГ)"

        try:
            month, year = expiry.split('/')
            month = int(month)
            year = int(year)
            current_year = datetime.now().year % 100
            current_month = datetime.now().month

            if month < 1 or month > 12:
                return False, "Некорректный месяц"

            if year < current_year or (year == current_year and month < current_month):
                return False, "Срок действия карты истек"
        except:
            return False, "Некорректный срок действия"

        if not cvv or not cvv.isdigit() or len(cvv) != 3:
            return False, "Некорректный CVV код"

        if not cardholder or len(cardholder) < 3:
            return False, "Укажите имя держателя карты"

        if not re.match(r'^[A-Za-zА-Яа-я\s]+$', cardholder):
            return False, "Имя держателя карты должно содержать только буквы"

        return True, "OK"

    @staticmethod
    def validate_sbol(sbol_data: Dict) -> Tuple[bool, str]:

        phone = re.sub(r'\D', '', sbol_data.get('phone', ''))
        account = re.sub(r'\D', '', sbol_data.get('account', ''))

        if not phone or len(phone) != 10:
            return False, "Некорректный номер телефона (должен содержать 10 цифр)"

        if not account:
            return False, "Введите номер карты или счета"

        if len(account) < 16:
            return False, "Некорректный номер карты/счета"

        return True, "OK"

    @staticmethod
    def validate_yoomoney(data: Dict) -> Tuple[bool, str]:
        email = data.get('email', '').strip()
        password = data.get('password', '')

        if not email or '@' not in email:
            return False, "Некорректный email"

        if not password or len(password) < 4:
            return False, "Некорректный пароль (минимум 4 символа)"

        return True, "OK"

    @staticmethod
    def _luhn_check(card_number: str) -> bool:
        digits = [int(d) for d in card_number]
        for i in range(len(digits) - 2, -1, -2):
            digits[i] *= 2
            if digits[i] > 9:
                digits[i] -= 9
        return sum(digits) % 10 == 0
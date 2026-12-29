"""Простой тестовый модуль для проверки удаленного импорта (из инструкции ЛР-2)."""


def myfoo() -> str:
    author = "Artem38180"
    message = f"{author}'s remote module is imported successfully!"
    print(message)
    return message

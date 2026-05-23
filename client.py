"""
Универсальный клиент для работы с эхо-серверами.
Поддерживает команды и обработку разрыва соединения.

Команды клиента:
    /exit - отключиться от сервера
    /shutdown - выключить сервер (если есть права)
"""

import socket
import sys


class EchoClient:
    """
    Клиент для работы с эхо-сервером.
    """

    def __init__(self, host='localhost', port=8888):
        """
        Инициализация клиента.

        Аргументы:
            host: Адрес сервера
            port: Порт сервера
        """
        self.host = host
        self.port = port
        self.socket = None
        self.connected = False

    def connect(self):
        """Подключение к серверу."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.connected = True
            print(f"Подключен к серверу {self.host}:{self.port}")
            print("Команды:")
            print("  /exit - отключиться от сервера")
            print("  /shutdown - выключить сервер")
            print()
            return True

        except ConnectionRefusedError:
            print(f"Ошибка: Сервер {self.host}:{self.port} не доступен")
            return False
        except Exception as e:
            print(f"Ошибка подключения: {e}")
            return False

    def send_message(self, message):
        """
        Отправка сообщения на сервер.

        Аргументы:
            message: Текст сообщения

        Returns:
            bool: True если сообщение отправлено успешно
        """
        if not self.connected:
            print("Нет подключения к серверу")
            return False

        try:
            self.socket.send(message.encode('utf-8'))

            # Получаем ответ
            response = self.socket.recv(1024).decode('utf-8')
            print(f"Ответ: {response}")
            return True

        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            print("\nСоединение с сервером разорвано")
            self.connected = False
            return False
        except Exception as e:
            print(f"Ошибка при отправке: {e}")
            self.connected = False
            return False

    def run(self):
        """Основной цикл работы клиента."""
        if not self.connect():
            return

        print("Введите сообщение (или команду):")

        while self.connected:
            try:
                # Получаем ввод пользователя
                user_input = input("> ").strip()

                # Проверка на пустой ввод (просто Enter)
                if not user_input:
                    print("Введите сообщение или команду")
                    continue

                # Обработка команды /exit
                if user_input.lower() == '/exit':
                    print("Отключение от сервера...")
                    break

                # Отправка сообщения
                if not self.send_message(user_input):
                    break

            except KeyboardInterrupt:
                print("\nОтключение по запросу пользователя")
                break
            except EOFError:
                break
            except Exception as e:
                print(f"Ошибка: {e}")
                break

        self.close()
        print("Клиент завершил работу")

    def close(self):
        """Закрытие соединения."""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.connected = False


def main():
    """Запуск клиента."""
    # Параметры можно изменить через аргументы командной строки
    host = sys.argv[1] if len(sys.argv) > 1 else 'localhost'
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8888

    client = EchoClient(host, port)
    client.run()


if __name__ == "__main__":
    main()
"""
Расширенный эхо-сервер (работает с одним клиентом).
Улучшенная версия с обработкой ошибок и командами.

Команды клиента:
    /exit - отключить клиента от сервера
    /shutdown - выключить сервер
"""

import socket
import sys


class ExtendedServer:
    """
    Расширенный эхо-сервер для работы с одним клиентом.
    """

    def __init__(self, host='localhost', port=8888):
        """
        Инициализация сервера.

        Аргументы:
            host: Адрес сервера (по умолчанию localhost)
            port: Порт сервера (по умолчанию 8888)
        """
        self.host = host
        self.port = port
        self.server_socket = None
        self.client_socket = None
        self.running = True

    def start(self):
        """Запуск сервера."""
        try:
            # Создаём сокет
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(1)

            print(f"Сервер запущен на {self.host}:{self.port}")
            print("Ожидание подключения клиента...")

            # Принимаем подключение
            self.client_socket, client_address = self.server_socket.accept()
            print(f"Клиент подключен: {client_address}")
            print("Для отключения сервера введите /shutdown\n")

            # Основной цикл обработки сообщений
            self.handle_client()

        except KeyboardInterrupt:
            print("\nСервер остановлен пользователем")
        except Exception as e:
            print(f"Ошибка сервера: {e}")
        finally:
            self.shutdown()

    def handle_client(self):
        """Обработка сообщений от клиента."""
        while self.running:
            try:
                # Получаем сообщение от клиента
                data = self.client_socket.recv(1024)

                # Проверка на пустое сообщение (клиент отключился)
                if not data:
                    print("Клиент отключился")
                    break

                message = data.decode('utf-8').strip()

                # Обработка пустого сообщения (просто Enter)
                if not message:
                    print("⚠Получено пустое сообщение, игнорируем")
                    continue

                print(f"Получено: {message}")

                # Обработка команд
                if message.lower() == '/exit':
                    print("Клиент отключился по команде")
                    break

                elif message.lower() == '/shutdown':
                    print("Сервер выключается по команде клиента")
                    self.running = False
                    break

                else:
                    # Эхо-ответ
                    response = f"Эхо: {message}"
                    self.client_socket.send(response.encode('utf-8'))
                    print(f"Отправлено: {response}")

            except ConnectionResetError:
                print("Соединение разорвано клиентом")
                break
            except ConnectionAbortedError:
                print("Соединение прервано")
                break
            except Exception as e:
                if self.running:
                    print(f"Ошибка при обработке: {e}")
                break

    def shutdown(self):
        """Корректное завершение работы сервера."""
        print("\nОстановка сервера...")

        # Закрываем клиентский сокет
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass

        # Закрываем серверный сокет
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass

        print("Сервер остановлен")


def main():
    """Запуск сервера."""
    # Параметры можно изменить через аргументы командной строки
    host = sys.argv[1] if len(sys.argv) > 1 else 'localhost'
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8888

    server = ExtendedServer(host, port)
    server.start()


if __name__ == "__main__":
    main()
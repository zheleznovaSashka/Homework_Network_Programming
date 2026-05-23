"""
Многопоточный эхо-сервер (работает с несколькими клиентами).
Улучшенная версия с обработкой ошибок и командами.

Команды клиента:
    /exit - отключить клиента от сервера
    /shutdown - выключить сервер
"""

import socket
import threading
import sys


class ClientHandler:
    """Обработчик подключённого клиента."""

    def __init__(self, client_socket, client_address, server):
        """
        Инициализация обработчика клиента.

        Аргументы:
            client_socket: Сокет клиента
            client_address: Адрес клиента
            server: Ссылка на сервер
        """
        self.client_socket = client_socket
        self.client_address = client_address
        self.server = server
        self.running = True

    def handle(self):
        """Обработка сообщений от клиента."""
        print(f"Клиент подключен: {self.client_address}")

        while self.running and self.server.running:
            try:
                # Получаем сообщение от клиента
                data = self.client_socket.recv(1024)

                # Проверка на пустое сообщение (клиент отключился)
                if not data:
                    print(f"Клиент {self.client_address} отключился")
                    break

                message = data.decode('utf-8').strip()

                # Обработка пустого сообщения (просто Enter)
                if not message:
                    continue

                print(f"[{self.client_address}] Получено: {message}")

                # Обработка команд
                if message.lower() == '/exit':
                    print(f"Клиент {self.client_address} отключился по команде")
                    break

                elif message.lower() == '/shutdown':
                    print(f"Сервер выключается по команде от {self.client_address}")
                    self.server.running = False
                    break

                else:
                    # Эхо-ответ
                    response = f"Эхо: {message}"
                    self.client_socket.send(response.encode('utf-8'))
                    print(f"[{self.client_address}] Отправлено: {response}")

            except ConnectionResetError:
                print(f"Соединение с {self.client_address} разорвано")
                break
            except ConnectionAbortedError:
                print(f"Соединение с {self.client_address} прервано")
                break
            except Exception as e:
                if self.server.running:
                    print(f"Ошибка при обработке {self.client_address}: {e}")
                break

        # Закрываем соединение с клиентом
        self.close()

    def close(self):
        """Закрытие соединения с клиентом."""
        try:
            self.client_socket.close()
        except:
            pass
        print(f"Клиент {self.client_address} отключён")


class MultithreadedServer:
    """
    Многопоточный эхо-сервер для работы с несколькими клиентами.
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
        self.running = True
        self.clients = []
        self.threads = []

    def start(self):
        """Запуск сервера."""
        try:
            # Создаём сокет
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)

            print(f"Многопоточный сервер запущен на {self.host}:{self.port}")
            print("Ожидание подключения клиентов...")
            print("Для остановки сервера нажмите Ctrl+C\n")

            # Основной цикл принятия подключений
            while self.running:
                try:
                    # Принимаем подключение с таймаутом
                    self.server_socket.settimeout(1.0)
                    client_socket, client_address = self.server_socket.accept()

                    # Создаём обработчик клиента
                    handler = ClientHandler(client_socket, client_address, self)

                    # Запускаем поток для клиента
                    thread = threading.Thread(target=handler.handle)
                    thread.daemon = True
                    thread.start()

                    self.clients.append(handler)
                    self.threads.append(thread)

                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        print(f"Ошибка при принятии подключения: {e}")

        except KeyboardInterrupt:
            print("\nСервер остановлен пользователем")
        except Exception as e:
            print(f"Ошибка сервера: {e}")
        finally:
            self.shutdown()

    def shutdown(self):
        """Корректное завершение работы сервера."""
        print("\nОстановка сервера...")

        # Отключаем всех клиентов
        for client in self.clients:
            client.running = False
            client.close()

        # Закрываем серверный сокет
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass

        # Ожидаем завершения всех потоков
        for thread in self.threads:
            try:
                thread.join(timeout=1.0)
            except:
                pass

        print("Сервер остановлен")


def main():
    """Запуск сервера."""
    # Параметры можно изменить через аргументы командной строки
    host = sys.argv[1] if len(sys.argv) > 1 else 'localhost'
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8888

    server = MultithreadedServer(host, port)
    server.start()


if __name__ == "__main__":
    main()
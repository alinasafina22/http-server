import socket

from methods import HttpMethods
from response_builder import HttpResponse
from status_codes import StatusCode

MSG_TERMINATOR = b"\r\n\r\n"

def parse_request(request: bytes):
    request_text = request.decode()
    request_line = request_text.split("\r\n")[0]
    method, path, _ = request_line.split()
    return method, path


def listen_and_serve_forever() -> None:
    """Сервер, который реализует http протокол"""

    listening_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    with listening_socket:
        # позволяет не дожидаться, пока старый сокет проживет состояние TIME_WAIT
        listening_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        # socket.AF_INET требует указания адреса хоста и порта
        # другие домены могут требовать другие аргументы
        # например, socket.AF_UNIX требует указать имя файла
        listening_socket.bind(("127.0.0.1", 9000))

        # аргумент 5 это backlog - максимальный размер очереди ожидающих подключения клиентов
        listening_socket.listen(5)

        print(f"сервер слушает {listening_socket.getsockname()}")

        while True:
            # .accept() блокирующий вызов, он вернет управление тогда, когда подключится очередной клиент
            # client_addr зависит от домена, для AF_INET это адрес хоста и порт
            # для других доменов будут другие значения
            connected_socket, client_addr = listening_socket.accept()

            print(f"новое подключение от {client_addr}")

            socket_closed_by_client = False
            client_request_processed = False
            with connected_socket:
                while not client_request_processed:
                    print(f"накапливаем сообщение клиента {client_addr}")

                    client_message = b""
                    while not client_message.endswith(MSG_TERMINATOR):
                        # .recv() блокирующий вызов, он вернет управление тогда,
                        # когда в буфере сокета накопится хотя бы 1 байт
                        # message_chunk может быть меньше чем 32 байт, но гарантированно не больше
                        message_chunk = connected_socket.recv(32)

                        print(f"получили от клиента {len(message_chunk)} байт")

                        # клиент закрыл свой сокет
                        if not message_chunk:
                            socket_closed_by_client = True
                            break

                        client_message += message_chunk

                    if socket_closed_by_client:
                        print(f"клиент {client_addr} прервал соединение")
                        client_request_processed = True
                        break

                    print(f"достигнут конец сообщения клиента {client_addr}")

                    # обрабатываем сообщение в соответствии с нашим протоколом
                    client_message = client_message[:-len(MSG_TERMINATOR)]
                    method, path = parse_request(client_message)
                    request = HttpMethods(path)

                    if method == "GET":
                        data_to_send = request.get()
                    elif method == "HEAD":
                        data_to_send = request.head()
                    else:
                        data_to_send = HttpResponse(status_code=StatusCode.METHOD_NOT_ALLOWED).response()

                    connected_socket.sendall(data_to_send)

                    connected_socket.shutdown(socket.SHUT_RD | socket.SHUT_WR)

                    print(f"клиент {client_addr} получил ответ")
                    client_request_processed = True

            print("---")


if __name__ == "__main__":
    listen_and_serve_forever()

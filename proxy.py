import socket
import json
from utils import create_HTTP_message, recv_message

if __name__ == "__main__":
    buff_size = 30
    # tupla (IP, port) del proxy, la IP se debe cambiar por la IP donde se correra el codigo
    new_socket_address = ('localhost', 8000)

    print('Creando socket - Servidor')
    proxy_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    proxy_socket.bind(new_socket_address)
    proxy_socket.listen(3)

    print('... Esperando clientes')
    while True:
        client_socket, client_socket_address = proxy_socket.accept()

        # Recibir mensaje del cliente 
        parsed = recv_message(client_socket, buff_size)


        # JSON con los dominios bloqueadas y palabras no permitidas
        with open('proxy_forb.json') as file:
            data = json.load(file)

        if parsed['start_line'].split( )[0] == 'CONNECT': #Solo nos importa HTTP Request
            continue
        elif parsed['start_line'].find('/gatito-LoP.jpg') != -1: #GET de la imagen
            parsed['start_line'] = parsed['start_line'].split(" ")[-1] + ' 200 OK'
            parsed['Content-Type'] = 'image/jpg'
            with open('gatito-LoP.jpg', 'rb') as file:
                img = file.read()
            parsed['Content-Length'] = str(len(img))
            parsed['body'] = img

        # En caso de que se este pidiendo una pagina bloqueada se entrega un error 403
        elif parsed['start_line'].split( )[1][7:] in data['blocked']:
            parsed['start_line'] = parsed['start_line'].split(" ")[-1] + ' 403 FORBIDDEN'
            parsed['Content-Type'] = 'text/html; charset=UTF-8'
            with open('forbidden.html', 'r', encoding='utf-8') as html:
                html_str = html.read()
            parsed['Content-Length'] = str(len(html_str.encode()))
            parsed['body'] = html_str.encode()

        else:
            host = parsed['Host']
            server_address = (host.split(':')[0], int(host.split(':')[1])) if ':' in host else (host, 80) 
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.connect(server_address)

            parsed['X-ElQuePregunta'] = 'Ricardo Ogno'
            response_server = create_HTTP_message(parsed)
            server_socket.send(response_server)

            # Recibir respuesta del server
            parsed = recv_message(server_socket, buff_size)

            server_socket.close()
            print(f"conexión con server ha sido cerrada")

            # Si es que en la pagina devuelta por el servidor contiene alguna palabra prohibida
            # la cambiamos como se indica en el JSON
            for word in data['forbidden_words']:
                for key, item in word.items():
                    parsed['body'] = parsed['body'].replace(key.encode(), item.encode())
            parsed['Content-Length'] = str(len(parsed['body']))

        redirect_message = create_HTTP_message(parsed)
        client_socket.send(redirect_message)

        client_socket.close()
        print(f"conexión con cliente {client_socket_address} ha sido cerrada")
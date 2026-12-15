
def parse_HTTP_message(http_message: bytes):
    """ Recibe un mensaje HTTP en bytes y lo transforma a un diccionario.\n
        
        La primera linea del HEAD se guarda con la key 'start_line', mientras que los demas headers
        se guardan en el diccionario con la key siendo el nombre del header y el valor el contenido de este,
        a todos los headers se les hace decode() para gaurdarlos como string.\n

        Si es que el mensaje contiene body este se guarda en el diccionario con key 'body' y el contenido
        se guarda en bytes, es decir, sin hacerle decode() 

        Args:
            http_message (bytes): mensaje HTTP en bytes

        Returns:
            diccionario con el mensaje
    """
    # separamos head del body
    message_split = http_message.split(b'\r\n\r\n')  
    head = message_split[0].split(b'\r\n')
    body = message_split[1]

    HTTP_message = dict()
    HTTP_message['start_line'] = head[0].decode()

    for header in head[1:]:
        header_decoded = header.decode()
        header_split = header_decoded.split(': ')
        header_name = header_split[0]
        header_content = header_split[1].strip()
        HTTP_message[header_name] = header_content

    if len(body) > 0:
        HTTP_message['body'] = body

    return HTTP_message


def create_HTTP_message(http_message_parsed: dict):
    """ Recibe un mensaje HTTP guardado en un diccionario (mismo formato del que la funcion parse_HTTP_message retorna)
        y lo convierte en un mensaje HTTP en bytes.

        Args:
            http_message_parsed (dict): mensaje HTTP guardado en un diccionario

        Returns:
            mensaje HTTP en bytes
    """
    # variable que guardar el mensaje HTTP
    final_message = b''

    has_body = False
    for key, value in http_message_parsed.items():
        if key == 'start_line':
            # La start line es unicamente el valor ya que no tiene nombre de header dentro del HEAD
            start_line = value
            final_message += start_line.encode() + b'\r\n'
        elif key != 'body':
            # Los headers son del tipo 'Nombre-del-header: contenido del header'
            final_message += key.encode() + b': ' + value.encode() + b'\r\n'
        else:
            has_body = True

    final_message += b'\r\n'        
    if has_body:
        # de haber body se añade al mensaje, como se guardo en bytes
        # no se le debe de hacer encode()
        final_message += http_message_parsed['body']

    # Retornamos el mensaje HTTP en bytes
    return final_message


def recv_message(socket, buff_size: int):
    """ El tamaño del buffer puede ser menor que el largo del mensaje por lo que nos aseguramos de 
        tenerlo completo, primero vemos si en el mensaje recibido tenemos el final del head (),
        luego si es que hay body ocupamos el header Content-length para asegurarnos de tenerlo completo.

        Args:
            socket (socket): objeto de tipo socket en donde se recibira el mensaje
            buff_size (int): tamaño del buffer que se recibira por el socket

        Returns:
            mensaje HTTP completo ya parseado
    """
    message = socket.recv(buff_size)
            
    while message.find(b'\r\n\r\n') == -1:
        message += socket.recv(buff_size)

    parsed = parse_HTTP_message(message)
    if 'Content-Length' in parsed.keys():
        while len(parsed['body']) < int(parsed['Content-Length']):
            message += socket.recv(buff_size)
            parsed = parse_HTTP_message(message)

    return parsed
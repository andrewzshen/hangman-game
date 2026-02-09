import sys
import socket
import threading
import random

MAX_CLIENTS = 3

client_lock = threading.Lock()
num_clients = 0

def read_words():
    with open("hangman_words.txt", "r") as f:
        return [word.strip().lower() for word in f]

def send_control_msg(client_socket, message):
    client_socket.sendall(message.encode("ascii"))

def send_game_packet(client_socket, display, incorrect):
    client_socket.sendall(message.encode("ascii"))
    
def recv_message(client_socket, message):
    client_socket.sendall(message.encode("ascii"))

def handle_client(client_socket, addr):
    global num_clients

    with client_lock:
        if num_clients > MAX_CLIENTS:
            send_control_msg(client_socket, "server-overloaded")
            client_socket.close()
            return
        num_clients += 1

    try:
        if not client_socket.recv(1):
            return
        
        words = read_words()
        num_words = len(words)
        word = words[random.randrange(0, num_words)]

        guessed = set()
        incorrect = []
        display = ["_"] * len(word) 

        send_game_packet(client_socket, display, incorrect)

        while True:
            data = client_socket.recv(2)
            
            if not data:
                break

            guess = chr(data[1])

            if guess in guessed or guess in incorrect:
                send_game_packet(client_socket, display, incorrect)
                continue

    finally:
        client_socket.close()
        with client_lock:
            num_clients -= 1

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 hangman_server.py <port>")

    port = int(sys.argv[1])

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind(("", port))
        server_socket.listen()

        print(f"Hangman server listening on port {port}")

        while True:
            client_socket, addr = server_socket.accept()
            thread = threading.Thread(target=handle_client, args=(client_socket, addr))
            thread.daemon = True
            thread.start()

if __name__ == "__main__":
    main()

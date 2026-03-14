import socket
from PIL import Image
import os

BUFFER = 4096

phone_ip = input("Enter phone IP: ")
port = int(input("Enter port: "))

while True:

    pdf_name = input("\nEnter name for the new PDF (or 'exit'): ")

    if pdf_name.lower() == "exit":
        break

    if not pdf_name.endswith(".pdf"):
        pdf_name += ".pdf"

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((phone_ip, port))

    client.send("GET_IMAGES".encode())

    count = int(client.recv(BUFFER).decode())
    client.send("OK".encode())

    if count == 0:
        print("No images found on phone.")
        client.close()
        continue

    downloaded = []

    # -------------------
    # Download images
    # -------------------

    for i in range(count):

        info = client.recv(BUFFER).decode()
        filename, size = info.split("|")
        size = int(size)

        client.send("OK".encode())

        with open(filename, "wb") as f:

            received = 0

            while received < size:
                data = client.recv(BUFFER)
                f.write(data)
                received += len(data)

        downloaded.append(filename)

        client.send("DONE".encode())

    client.close()

    print("Downloaded", count, "images")

    # -------------------
    # Create PDF with USER NAME
    # -------------------

    images = []

    for file in downloaded:

        img = Image.open(file)

        if img.mode != "RGB":
            img = img.convert("RGB")

        images.append(img)

    images[0].save(
        pdf_name,
        save_all=True,
        append_images=images[1:]
    )

    print("PDF saved as:", pdf_name)

    # delete temporary images

    for file in downloaded:
        os.remove(file)

    # -------------------
    # Send PDF copy to phone
    # -------------------

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((phone_ip, port))

    client.send("SEND_PDF".encode())

    size = os.path.getsize(pdf_name)

    client.send(f"{pdf_name}|{size}".encode())
    client.recv(BUFFER)

    with open(pdf_name, "rb") as f:

        while True:
            data = f.read(BUFFER)

            if not data:
                break

            client.send(data)

    client.recv(BUFFER)

    client.close()

    print("PDF copy sent to phone.")
FROM python:3.10-slim-bullseye

RUN apt update && apt upgrade -y && apt install git ffmpeg -y
COPY requirements.txt /requirements.txt

RUN pip3 install -U pip && pip3 install -U -r /requirements.txt
RUN mkdir /SS-File-Store
WORKDIR /SS-File-Store
COPY . /SS-File-Store

CMD ["python3", "bot.py"]

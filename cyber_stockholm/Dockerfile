FROM debian:stable

RUN apt-get update && apt-get install -y --no-install-recommends \
	python3 \
	python3-venv \
	python3-pip \
	&& rm -rf /var/lib/apt/lists/*

RUN mkdir -p /home/infection
RUN mkdir -p /home/infection/dir
RUN mkdir -p /home/infection/dir/subdir
RUN echo "hola" > /home/infection/archive1.doc
RUN echo "chris tiene hambre" > /home/infection/dir/archive2.pdf
RUN echo "chanin dice hola" > /home/infection/dir/subdir/archive3.txt
RUN echo "no modificar" > /home/infection/dir/subdir/archive4.CantTouchThis
COPY chanin_2.jpg /home/infection/dir/subdir/

COPY stockholm.py /home
COPY requirements.txt /home

RUN chmod 755 /home/stockholm.py

WORKDIR /home

CMD ["sleep", "infinity"]
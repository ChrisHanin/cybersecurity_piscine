FROM debian:stable

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    iproute2 \
    net-tools \
    iputils-ping \
    vsftpd \
    ftp \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y python3-scapy

# Configurar vsftpd
RUN echo "anonymous_enable=YES" > /etc/vsftpd.conf && \
    echo "listen=YES" >> /etc/vsftpd.conf && \
    echo "listen_ipv6=NO" >> /etc/vsftpd.conf && \
    echo "write_enable=YES" >> /etc/vsftpd.conf && \
    echo "anon_upload_enable=YES" >> /etc/vsftpd.conf && \
    echo "anon_mkdir_write_enable=YES" >> /etc/vsftpd.conf && \
	echo "anon_other_write_enable=YES" >> /etc/vsftpd.conf && \
    echo "allow_writeable_chroot=YES" >> /etc/vsftpd.conf && \
    echo "anon_root=/srv/ftp" >> /etc/vsftpd.conf && \
    echo "secure_chroot_dir=/var/run/vsftpd/empty" >> /etc/vsftpd.conf

# Directorios vsftpd
RUN mkdir -p /var/run/vsftpd/empty /srv/ftp/upload && \
    chmod 755 /srv/ftp && \
    chmod 777 /srv/ftp/upload

# Archivo de prueba
RUN echo "archivo de prueba ftp" > /srv/ftp/archivo.txt

COPY inquisitor.py /home
RUN chmod 755 /home/inquisitor.py

WORKDIR /home

CMD ["sleep", "infinity"]
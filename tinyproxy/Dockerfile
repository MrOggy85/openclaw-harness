# source: https://github.com/tinyproxy/tinyproxy/issues/501#issuecomment-2256073227

FROM debian:bookworm-slim AS build-stage

ENV DEBIAN_FRONTEND noninteractive
RUN apt-get update && \
    apt-get --yes upgrade && \
    apt-get --yes install git build-essential automake libpcre3-dev && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

#RUN adduser --shell /bin/false builder
#USER builder

#WORKDIR /home/builder
ARG GIT_REPO=https://github.com/tinyproxy/tinyproxy.git
ARG GIT_TAG=1.11.2
RUN git clone --depth 1 $GIT_REPO --branch $GIT_TAG tinyproxy

#WORKDIR /home/builder/tinyproxy
WORKDIR /tinyproxy

RUN ./autogen.sh
RUN ./configure --enable-filter
#    LDFLAGS=-static ./configure \
#      --prefix= \
#      --enable-filter \
#      --disable-xtinyproxy \
#      --disable-upstream \
#      --disable-reverse \
#      --disable-transparent \
#      --disable-manpage_support
RUN make
RUN make install

#FROM scratch AS run-stage

#ARG USER_ID=1000

#COPY --from=build-stage --chown=0 /tinyproxy/src/tinyproxy /

USER ${USER_ID}

#RUN mkdir -p /usr/local/var/log/tinyproxy
#RUN touch /usr/local/var/log/tinyproxy/tinyproxy.log

CMD ["/usr/local/bin/tinyproxy", "-d", "-c", "/tinyproxy.conf"]

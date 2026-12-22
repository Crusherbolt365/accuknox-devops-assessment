FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends bash cowsay fortune-mod fortunes-min netcat-openbsd ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 app
ENV PATH="/usr/games:${PATH}"
WORKDIR /home/app
COPY --chmod=755 wisecow.sh /usr/local/bin/wisecow
USER 10001:10001
EXPOSE 4499
CMD ["/usr/local/bin/wisecow"]

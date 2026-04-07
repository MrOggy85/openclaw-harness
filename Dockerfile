FROM debian:trixie

# Avoid interactive prompts during package installs
ENV DEBIAN_FRONTEND=noninteractive

# Copy and run the install script
COPY install.sh /tmp/install.sh
RUN chmod +x /tmp/install.sh && /tmp/install.sh && rm /tmp/install.sh

# Create unprivileged user matching host UID/GID to keep volume ownership clean
RUN groupadd -g 1002 openclaw && \
    useradd -u 1002 -g 1002 -m -s /bin/bash openclaw

USER openclaw
WORKDIR /home/openclaw

# Keep the container alive — you docker exec into it
CMD ["tail", "-f", "/dev/null"]

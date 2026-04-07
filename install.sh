#!/usr/bin/env bash
set -euo pipefail

echo "==> Updating apt..."
apt-get update -y

echo "==> Installing base utilities..."
apt-get install -y --no-install-recommends \
    curl \
    wget \
    git \
    vim \
    nano \
    htop \
    tmux \
    unzip \
    zip \
    ca-certificates \
    gnupg \
    lsb-release \
    procps \
    build-essential \
    python3 \
    python3-pip \
    jq \
    less \
    rsync \
    openssh-client

echo "==> Installing Node.js (LTS)..."
curl -fsSL https://deb.nodesource.com/setup_lts.x | bash -
apt-get install -y nodejs

echo "==> Installing global npm tools..."
npm install -g npm@latest
npm install -g pnpm

echo "==> Cleaning up..."
apt-get clean
rm -rf /var/lib/apt/lists/*

echo "==> Install complete."

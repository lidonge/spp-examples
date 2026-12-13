FROM php:8.3-cli
RUN apt-get update -qq && apt-get install -y -qq unzip git > /dev/null && rm -rf /var/lib/apt/lists/*
COPY --from=composer:2 /usr/bin/composer /usr/local/bin/composer

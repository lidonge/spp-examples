#!/bin/bash
# Install the gems the oracle needs (any Ruby 3.3 or newer): the versions the pinned Solidus resolves are money 6.19.0, monetize 1.13.0, activesupport 8.1.x, bigdecimal 4.x
set -e
gem install --no-document money:6.19.0 monetize:1.13.0 activesupport bigdecimal

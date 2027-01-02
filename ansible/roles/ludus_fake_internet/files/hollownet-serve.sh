#!/bin/sh
# Start Hollownet with the answer address read at start time.
# Usage: hollownet-serve.sh <hollownet binary> serve [args...]
set -eu
bin=$1
cmd=$2
shift 2
ip=${HOLLOWNET_ANSWER_IP:-}
if [ -z "$ip" ]; then
  ip=$(ip -4 -o route get 192.0.2.254 2>/dev/null | sed -n 's/.* src \([0-9.]*\).*/\1/p')
fi
if [ -z "$ip" ]; then
  echo "hollownet-serve: no IPv4 address on the default route" >&2
  exit 1
fi
exec "$bin" "$cmd" --answer-ip "$ip" "$@"

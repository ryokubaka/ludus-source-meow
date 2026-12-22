#!/bin/bash
# Select Kibana feature .all privileges for the SOC admin role.
#
# Elastic 9.4 (Security Onion 3.3) splits Detection & Response into
# securitySolutionAlerts and securitySolutionRules. Those .all privileges
# must be present or Alerts and Rules stay hidden.
#
# Elastic 9.0 (Security Onion 2.4) has no Alerts or Rules feature. Rules
# and alerts stay under the Security feature (feature_siem / feature_siemV*).
# Requiring the 9.4 names fails the grant on that stack.
set -euo pipefail

priv_json=$(cat)
if ! jq -e '.["kibana-.kibana"] | type == "object"' >/dev/null <<<"$priv_json"; then
  echo "Kibana privilege lookup failed: $(printf '%s' "$priv_json" | head -c 400)" >&2
  exit 1
fi

# Feature privileges only. The base "all" privilege makes Kibana ignore
# them, and a .read entry can hide the matching .all entry.
privs=$(jq -c '
  .["kibana-.kibana"]
  | keys
  | map(select(endswith(".all") and (startswith("reserved") | not)))
' <<<"$priv_json")

npriv=$(jq 'length' <<<"$privs")
if [[ "$npriv" -lt 1 ]]; then
  echo "no Kibana privileges returned" >&2
  exit 1
fi

dump_security() {
  jq -r '
    .["kibana-.kibana"]
    | keys[]
    | select(test("securitySolution") or test("^feature_siem"))
  ' <<<"$priv_json" >&2
}

has_feature() {
  local pattern="$1"
  jq -e --arg pattern "$pattern" '
    .["kibana-.kibana"] | keys | map(select(test($pattern))) | length > 0
  ' >/dev/null <<<"$priv_json"
}

has_all() {
  local pattern="$1"
  jq -e --arg pattern "$pattern" '
    map(select(test($pattern))) | length > 0
  ' >/dev/null <<<"$privs"
}

if has_feature 'securitySolutionAlerts'; then
  if ! has_all 'securitySolutionAlerts'; then
    echo "this stack did not advertise a Security Alerts .all privilege" >&2
    dump_security
    exit 1
  fi
elif ! has_feature 'securitySolutionRules'; then
  # Older stacks keep Alerts and Rules inside the Security feature.
  if ! has_all '^feature_siem'; then
    echo "this stack did not advertise a Security .all privilege" >&2
    dump_security
    exit 1
  fi
fi

if has_feature 'securitySolutionRules'; then
  if ! has_all 'securitySolutionRules'; then
    echo "this stack did not advertise a Security Rules .all privilege" >&2
    dump_security
    exit 1
  fi
fi

printf '%s\n' "$privs"

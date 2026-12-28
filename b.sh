#!/bin/bash
# b.sh <name> : build the film into target/<name>, stops on failure
set -o pipefail; cd "$(dirname "$0")"; nice -n 15 ./scripts/bloodshot build balle_de_match 2>&1 | tail -${2:-14} && cp target/balle_de_match target/$1

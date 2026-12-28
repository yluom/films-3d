#!/bin/bash
# dump.sh dir : one two w1 w2 .c -> .dat
cd "$(dirname "$0")"
d=${D:-v1}
while read n k b; do [ -f $d/$n.c ] && ./solve dump $d/$n.c $k $d/$n.dat $n $b; done <<X
one .016666666667 ball1.log
two .016666666667 ball1.log
w1 .033333333333 ballw.log
w2 .033333333333
X

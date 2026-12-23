R=Ashish121930/ai-creator-agent; I=$1; A=$2; mkdir -p $A
for n in $(gh api "repos/$R/actions/runs/$I/artifacts?per_page=60" -q '.artifacts[].name'); do [ -f $A.$n ] || { rm -rf /tmp/dl; gh run download $I -R $R -n $n -D /tmp/dl && mv /tmp/dl/*.png $A/ && touch $A.$n; }; done; ls $A | wc -l
